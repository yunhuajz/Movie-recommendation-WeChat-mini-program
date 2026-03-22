"""Tests for LightGCN model."""

import pytest
import torch
import pandas as pd
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from learning.models.lightgcn_model import LightGCN
from learning.data.dataset import LightGCNDataset


class TestLightGCNInitialization:
    """Test LightGCN model initialization."""

    def test_model_initializes_with_correct_dimensions(self):
        """Test 1: Model initializes with correct dimensions."""
        model = LightGCN(num_users=6040, num_items=3706, embedding_dim=64, n_layers=3)

        assert model.num_users == 6040
        assert model.num_items == 3706
        assert model.num_nodes == 9746
        assert model.embedding_dim == 64
        assert model.n_layers == 3

    def test_initial_embeddings_are_learnable_parameters(self):
        """Test 2: Initial embeddings are learnable parameters."""
        model = LightGCN(num_users=6040, num_items=3706, embedding_dim=64, n_layers=3)

        # Check embedding parameter exists
        assert hasattr(model, 'embedding')
        assert model.embedding.weight.shape == torch.Size([9746, 64])
        assert model.embedding.weight.requires_grad

    def test_numel_parameters(self):
        """Verify total parameter count."""
        model = LightGCN(num_users=6040, num_items=3706, embedding_dim=64, n_layers=3)
        total_params = sum(p.numel() for p in model.parameters())
        assert total_params == 9746 * 64


class TestLightGCNPropagation:
    """Test LightGCN graph propagation."""

    def test_compute_norm_returns_correct_shape(self):
        """Test 3: forward() computes symmetric normalized adjacency correctly."""
        model = LightGCN(num_users=10, num_items=5, embedding_dim=8, n_layers=2)

        # Create simple edge_index: user 0 connected to item 0
        edge_index = torch.tensor([[0, 5], [5, 0]], dtype=torch.long).t()

        norm = model._compute_norm(edge_index, num_nodes=15)

        assert norm.shape == torch.Size([15])
        assert norm.min() > 0  # All nodes should have positive norm

    def test_propagate_returns_correct_shape(self):
        """Test 4: propagate() applies graph convolution and returns embeddings per layer."""
        model = LightGCN(num_users=10, num_items=5, embedding_dim=8, n_layers=2)

        # Create simple graph
        edge_index = torch.tensor([[0, 5], [5, 0]], dtype=torch.long).t()
        x = torch.randn(15, 8)
        norm = model._compute_norm(edge_index, num_nodes=15)

        out = model.propagate(x, edge_index, norm)

        assert out.shape == torch.Size([15, 8])

    def test_get_final_embeddings_aggregates_layers(self):
        """Test 5: get_final_embeddings() aggregates n_layers+1 embeddings with equal weights."""
        model = LightGCN(num_users=10, num_items=5, embedding_dim=8, n_layers=2)

        # Create fake layer embeddings
        layer_embeddings = [torch.randn(15, 8) for _ in range(3)]  # Layer 0, 1, 2

        final_emb = model.get_final_embeddings(layer_embeddings)

        assert final_emb.shape == torch.Size([15, 8])

        # Check equal weighting: should be mean of all layers
        expected = torch.stack(layer_embeddings, dim=0).mean(dim=0)
        assert torch.allclose(final_emb, expected)


class TestLightGCNPrediction:
    """Test LightGCN prediction methods."""

    def test_predict_rating_returns_value_in_range(self):
        """Test 6: predict_rating() returns value in [1.0, 5.0] range using sigmoid mapping."""
        model = LightGCN(num_users=10, num_items=5, embedding_dim=8, n_layers=2)

        # Set embeddings for testing (forward would normally set these)
        model.final_user_embeddings = torch.randn(10, 8)
        model.final_item_embeddings = torch.randn(5, 8)
        model.is_fitted = True

        pred = model.predict_rating(0, 0)

        assert isinstance(pred, float)
        assert 1.0 <= pred <= 5.0

    def test_predict_batch_returns_tensor(self):
        """Test batch prediction for multiple (user, item) pairs."""
        model = LightGCN(num_users=10, num_items=5, embedding_dim=8, n_layers=2)

        # Set embeddings
        model.final_user_embeddings = torch.randn(10, 8)
        model.final_item_embeddings = torch.randn(5, 8)

        user_ids = [0, 1, 2]
        movie_ids = [0, 1, 2]

        preds = model.predict_batch(user_ids, movie_ids)

        assert isinstance(preds, torch.Tensor)
        assert preds.shape == torch.Size([3])
        assert (preds >= 1.0).all() and (preds <= 5.0).all()


class TestLightGCNSaveLoad:
    """Test LightGCN save and load."""

    def test_save_and_load_preserves_parameters(self, tmp_path):
        """Test 7: Model can be saved and loaded preserving all parameters."""
        model = LightGCN(num_users=100, num_items=50, embedding_dim=32, n_layers=2)

        # Save
        save_path = tmp_path / "lightgcn_test.pth"
        model.save(save_path)

        # Load
        loaded_model = LightGCN.load(save_path)

        assert loaded_model.num_users == 100
        assert loaded_model.num_items == 50
        assert loaded_model.embedding_dim == 32
        assert loaded_model.n_layers == 2

        # Check embeddings are preserved
        assert torch.allclose(model.embedding.weight, loaded_model.embedding.weight)


class TestLightGCNInterface:
    """Test LightGCN interface matches SVD pattern."""

    def test_has_required_methods(self):
        """Verify all interface methods exist."""
        model = LightGCN(num_users=10, num_items=5, embedding_dim=8, n_layers=2)

        assert hasattr(model, 'fit')
        assert hasattr(model, 'predict_rating')
        assert hasattr(model, 'predict_batch')
        assert hasattr(model, 'evaluate_rating')
        assert hasattr(model, 'evaluate_ranking')
        assert hasattr(model, 'save')
        assert hasattr(model, 'load')


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
