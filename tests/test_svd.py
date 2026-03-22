"""Tests for SVD baseline model."""

import pickle
import pytest
import pandas as pd
import torch
import numpy as np
from pathlib import Path

from learning.models.svd_model import SVDModel


@pytest.fixture
def sample_ratings():
    """Create sample ratings DataFrame for testing."""
    return pd.DataFrame({
        'UserID': [1, 1, 1, 2, 2, 3, 3, 3, 3],
        'MovieID': [1, 2, 3, 1, 4, 2, 3, 5, 6],
        'Rating': [5, 3, 4, 4, 5, 2, 4, 3, 5],
        'Timestamp': [978300019, 978302109, 978301968, 978824123, 978824195,
                      978301752, 978302091, 978301590, 978300275]
    })


@pytest.fixture
def data_dir():
    """Path to MovieLens data directory."""
    return 'learning/ml-1m'


class TestSVDModel:
    """Test SVD model implementation."""

    def test_model_instantiation_default_params(self, data_dir):
        """Test 1: SVDModel can be instantiated with default hyperparameters."""
        model = SVDModel(data_dir=data_dir)

        assert model.n_factors == 50
        assert model.n_epochs == 20
        assert model.lr_all == 0.005
        assert model.reg_all == 0.02
        assert model.is_fitted is False

    def test_model_instantiation_custom_params(self, data_dir):
        """Test: SVDModel can be instantiated with custom hyperparameters."""
        model = SVDModel(
            data_dir=data_dir,
            n_factors=100,
            n_epochs=10,
            lr_all=0.01,
            reg_all=0.05
        )

        assert model.n_factors == 100
        assert model.n_epochs == 10
        assert model.lr_all == 0.01
        assert model.reg_all == 0.05

    def test_fit_accepts_dataframe(self, data_dir, sample_ratings):
        """Test 2: SVDModel.fit() accepts training DataFrame."""
        model = SVDModel(data_dir=data_dir, n_epochs=2)
        result = model.fit(sample_ratings)

        assert result is model  # Returns self for chaining
        assert model.is_fitted is True

    def test_predict_rating_returns_float(self, data_dir, sample_ratings):
        """Test 3: predict_rating returns float in range [1, 5]."""
        model = SVDModel(data_dir=data_dir, n_epochs=2)
        model.fit(sample_ratings)

        pred = model.predict_rating(user_id=1, movie_id=2)

        assert isinstance(pred, float)
        assert 1.0 <= pred <= 5.0

    def test_predict_rating_not_fitted_raises(self, data_dir):
        """Test: predict_rating raises error if model not fitted."""
        model = SVDModel(data_dir=data_dir)

        with pytest.raises(RuntimeError, match="Model not fitted"):
            model.predict_rating(user_id=1, movie_id=1)

    def test_predict_batch_returns_tensor(self, data_dir, sample_ratings):
        """Test 4: predict_batch returns tensor of predictions."""
        model = SVDModel(data_dir=data_dir, n_epochs=2)
        model.fit(sample_ratings)

        user_ids = [1, 1, 2]
        movie_ids = [1, 2, 4]

        preds = model.predict_batch(user_ids, movie_ids)

        assert isinstance(preds, torch.Tensor)
        assert preds.shape == (3,)
        assert (preds >= 1.0).all() and (preds <= 5.0).all()

    def test_predict_batch_valid_range(self, data_dir, sample_ratings):
        """Test: All batch predictions are in valid range."""
        model = SVDModel(data_dir=data_dir, n_epochs=2)
        model.fit(sample_ratings)

        user_ids = [1, 2, 3]
        movie_ids = [1, 4, 6]

        preds = model.predict_batch(user_ids, movie_ids)

        assert (preds >= 1.0).all()
        assert (preds <= 5.0).all()

    def test_save_and_load(self, data_dir, sample_ratings, tmp_path):
        """Test 5: SVDModel can be pickled and unpickled with same predictions."""
        model = SVDModel(data_dir=data_dir, n_epochs=2)
        model.fit(sample_ratings)

        # Get prediction before save
        pred_before = model.predict_rating(user_id=1, movie_id=2)

        # Save to file
        save_path = tmp_path / "svd_test.pkl"
        model.save(str(save_path))

        assert save_path.exists()

        # Load from file
        loaded_model = SVDModel.load(str(save_path))

        assert loaded_model.is_fitted is True

        # Prediction should be the same
        pred_after = loaded_model.predict_rating(user_id=1, movie_id=2)
        assert abs(pred_before - pred_after) < 1e-6

    def test_cold_start_returns_global_mean(self, data_dir, sample_ratings):
        """Test: Cold start (unknown user/movie) returns global mean."""
        model = SVDModel(data_dir=data_dir, n_epochs=2)
        model.fit(sample_ratings)

        # Predict for unknown user/movie
        pred = model.predict_rating(user_id=9999, movie_id=9999)

        # Should return global mean (average of all ratings)
        expected_mean = sample_ratings['Rating'].mean()
        assert abs(pred - expected_mean) < 0.5  # Should be close to mean

    def test_evaluate_rating_returns_metrics(self, data_dir, sample_ratings):
        """Test: evaluate_rating returns rmse and mae."""
        from learning.evaluator import Evaluator

        model = SVDModel(data_dir=data_dir, n_epochs=2)
        model.fit(sample_ratings)

        # Create test data
        test_df = pd.DataFrame({
            'UserID': [1, 2],
            'MovieID': [1, 4],
            'Rating': [4, 5]
        })

        evaluator = Evaluator(k=10)
        metrics = model.evaluate_rating(test_df, evaluator)

        assert 'rmse' in metrics
        assert 'mae' in metrics
        assert metrics['rmse'] >= 0
        assert metrics['mae'] >= 0

    def test_evaluate_ranking_returns_metrics(self, data_dir, sample_ratings):
        """Test: evaluate_ranking returns ranking metrics."""
        from learning.evaluator import Evaluator

        model = SVDModel(data_dir=data_dir, n_epochs=2)
        model.fit(sample_ratings)

        # Create test data
        test_df = pd.DataFrame({
            'UserID': [1, 1, 2, 2],
            'MovieID': [1, 2, 1, 4],
            'Rating': [5, 4, 4, 5]
        })

        evaluator = Evaluator(k=2)
        metrics = model.evaluate_ranking(test_df, evaluator, k=2)

        assert 'precision@2' in metrics
        assert 'recall@2' in metrics
        assert 'ndcg@2' in metrics
        assert 'hit_rate@2' in metrics
