"""LightGCN: Simplifying and Powering Graph Convolution Network for Recommendation.

Paper: https://arxiv.org/abs/2002.02126

LightGCN is a simplified Graph Convolution Network for recommendation that:
1. Removes feature transformation matrices (weight matrices)
2. Removes nonlinear activation functions
3. Uses only neighborhood aggregation with symmetric normalization
4. Aggregates embeddings from all layers for final representation

Architecture:
- Input: User-item bipartite graph with edge_index
- Propagation: E^(k+1) = D^-0.5 * A * D^-0.5 * E^(k)
- Aggregation: e_u = sum(E^(l) for l in 0..n_layers) / (n_layers + 1)
- Prediction: rating = 1 + 4 * sigmoid(user_emb · item_emb)

Example:
    >>> model = LightGCN(num_users=6040, num_items=3706, embedding_dim=64, n_layers=3)
    >>> model.fit(train_dataset, val_dataset)
    >>> results = model.evaluate_rating(test_df, evaluator)
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from pathlib import Path

from learning.evaluator import Evaluator
from learning.utils.constants import MIN_RATING, MAX_RATING


class LightGCN(nn.Module):
    """LightGCN model for recommendation.

    Simplified graph convolution network that learns user and item embeddings
    through neighborhood aggregation without feature transformation or
    nonlinear activation.

    Args:
        num_users: Number of users (6040 for MovieLens 1M)
        num_items: Number of items (3706 for MovieLens 1M)
        embedding_dim: Embedding dimension (default: 64)
        n_layers: Number of graph convolution layers (default: 3)
        node_dropout: Node dropout rate (default: 0.0)
        message_dropout: Message dropout rate (default: 0.0)
    """

    def __init__(self, num_users: int, num_items: int, embedding_dim: int = 64,
                 n_layers: int = 3, node_dropout: float = 0.0,
                 message_dropout: float = 0.0):
        super(LightGCN, self).__init__()

        self.num_users = num_users
        self.num_items = num_items
        self.num_nodes = num_users + num_items
        self.embedding_dim = embedding_dim
        self.n_layers = n_layers
        self.node_dropout = node_dropout
        self.message_dropout = message_dropout

        # Initialize embeddings with Xavier uniform
        self.embedding = nn.Embedding(self.num_nodes, embedding_dim)
        nn.init.xavier_uniform_(self.embedding.weight)

        # Final embeddings (computed during forward)
        self.final_user_embeddings = None
        self.final_item_embeddings = None

        # Training state
        self.is_fitted = False
        self.training_history = []

    def _compute_norm(self, edge_index: torch.Tensor, num_nodes: int) -> torch.Tensor:
        """Compute D^-0.5 for symmetric normalization.

        Computes the symmetric normalization coefficients for the adjacency
        matrix: norm[i] = 1 / sqrt(degree(i) + 1e-10)

        Args:
            edge_index: Edge index tensor of shape (2, num_edges)
            num_nodes: Total number of nodes

        Returns:
            Normalization coefficients of shape (num_nodes,)
        """
        row, col = edge_index

        # Count degrees (count both source and target nodes)
        deg = torch.zeros(num_nodes, device=edge_index.device, dtype=torch.float)
        deg.index_add_(0, row, torch.ones_like(row, dtype=torch.float))
        deg.index_add_(0, col, torch.ones_like(col, dtype=torch.float))

        # D^-0.5 with numerical stability
        deg_inv_sqrt = torch.pow(deg + 1e-10, -0.5)

        return deg_inv_sqrt

    def propagate(self, x: torch.Tensor, edge_index: torch.Tensor,
                  norm: torch.Tensor) -> torch.Tensor:
        """Single LightGCN propagation layer.

        Performs one graph convolution: E^(k+1) = D^-0.5 * A * D^-0.5 * E^(k)

        Args:
            x: Node embeddings of shape (num_nodes, embedding_dim)
            edge_index: Edge index of shape (2, num_edges)
            norm: Normalization coefficients of shape (num_nodes,)

        Returns:
            Updated embeddings of shape (num_nodes, embedding_dim)
        """
        row, col = edge_index

        # Apply D^-0.5 to embeddings (source side)
        x_norm = x * norm.view(-1, 1)

        # Message passing: aggregate neighbor features
        # For each node i, aggregate features from neighbors j
        out = torch.zeros_like(x)
        out.index_add_(0, row, x_norm[col])

        # Apply D^-0.5 again (target side)
        out = out * norm.view(-1, 1)

        return out

    def forward(self, edge_index: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """Full propagation returning final user and item embeddings.

        Args:
            edge_index: Edge index tensor of shape (2, num_edges)

        Returns:
            Tuple of (user_embeddings, item_embeddings)
        """
        # Initial embeddings
        all_embeddings = [self.embedding.weight]

        # Compute normalization
        norm = self._compute_norm(edge_index, self.num_nodes)

        # Propagate through layers
        current_embeddings = self.embedding.weight
        for _ in range(self.n_layers):
            current_embeddings = self.propagate(
                current_embeddings, edge_index, norm
            )
            all_embeddings.append(current_embeddings)

        # Aggregate embeddings from all layers
        final_embeddings = self.get_final_embeddings(all_embeddings)

        # Split into user and item embeddings
        user_embeddings = final_embeddings[:self.num_users]
        item_embeddings = final_embeddings[self.num_users:]

        # Store for later use
        self.final_user_embeddings = user_embeddings.detach()
        self.final_item_embeddings = item_embeddings.detach()

        return user_embeddings, item_embeddings

    def get_final_embeddings(self, embeddings_list: List[torch.Tensor]) -> torch.Tensor:
        """Aggregate embeddings from all layers with equal weights.

        Formula: E_final = sum(E^(l) for l in 0..n_layers) / (n_layers + 1)

        Args:
            embeddings_list: List of embeddings from each layer

        Returns:
            Aggregated embeddings
        """
        return torch.stack(embeddings_list, dim=0).mean(dim=0)

    def predict_rating(self, user_id: int, movie_id: int) -> float:
        """Predict rating for a single (user_id, movie_id) pair.

        Uses the formula: rating = 1 + 4 * sigmoid(user_emb · item_emb)
        This maps the dot product to the [1, 5] rating range.

        Args:
            user_id: User index (0-indexed)
            movie_id: Movie index (0-indexed)

        Returns:
            Predicted rating in range [1.0, 5.0]
        """
        if self.final_user_embeddings is None or self.final_item_embeddings is None:
            raise RuntimeError("Model must be fitted before prediction. Call fit() first.")

        # Get embeddings
        user_emb = self.final_user_embeddings[user_id]
        item_emb = self.final_item_embeddings[movie_id]

        # Compute score and map to [1, 5] range using linear scaling
        score = torch.dot(user_emb, item_emb)
        rating = 3.0 + 0.4 * score
        rating = torch.clamp(rating, MIN_RATING, MAX_RATING)

        return rating.item()

    def predict_batch(self, user_ids: List[int], movie_ids: List[int]) -> torch.Tensor:
        """Predict ratings for a batch of (user, movie) pairs.

        Args:
            user_ids: List of user indices
            movie_ids: List of movie indices

        Returns:
            Tensor of predicted ratings of shape (batch_size,)
        """
        if self.final_user_embeddings is None or self.final_item_embeddings is None:
            raise RuntimeError("Model must be fitted before prediction. Call fit() first.")

        # Get embeddings for the batch
        user_embs = self.final_user_embeddings[user_ids]  # (batch_size, embedding_dim)
        item_embs = self.final_item_embeddings[movie_ids]  # (batch_size, embedding_dim)

        # Compute scores and map to [1, 5] range using linear scaling
        scores = torch.sum(user_embs * item_embs, dim=1)
        ratings = 3.0 + 0.4 * scores
        ratings = torch.clamp(ratings, MIN_RATING, MAX_RATING)

        return ratings

    def compute_loss(self, edge_index: torch.Tensor, train_df: pd.DataFrame,
                     movie_id_map: Dict[int, int]) -> torch.Tensor:
        """Compute MSE loss on training ratings.

        Args:
            edge_index: Graph edge index
            train_df: Training DataFrame with UserID, MovieID, Rating
            movie_id_map: Mapping from original movie IDs to 0-indexed

        Returns:
            MSE loss tensor
        """
        # Forward pass to get embeddings
        user_embeddings, item_embeddings = self.forward(edge_index)

        # Collect predictions for all training samples
        users = []
        items = []
        ratings = []

        for _, row in train_df.iterrows():
            user_id = int(row['UserID']) - 1  # Convert to 0-indexed
            movie_id = movie_id_map[int(row['MovieID'])]
            rating = float(row['Rating'])

            users.append(user_id)
            items.append(movie_id)
            ratings.append(rating)

        # Get embeddings
        user_embs = user_embeddings[users]
        item_embs = item_embeddings[items]

        # Compute predictions using linear scaling
        scores = torch.sum(user_embs * item_embs, dim=1)
        preds = 3.0 + 0.4 * scores
        preds = torch.clamp(preds, MIN_RATING, MAX_RATING)

        # MSE loss
        targets = torch.tensor(ratings, dtype=torch.float, device=preds.device)
        loss = F.mse_loss(preds, targets)

        return loss

    def fit(self, train_dataset, val_dataset=None, epochs: int = 200,
            lr: float = 0.001, patience: int = 20,
            device: str = 'cpu', eval_freq: int = 1) -> 'LightGCN':
        """Train the LightGCN model with early stopping.

        Args:
            train_dataset: LightGCNDataset with training data
            val_dataset: Optional validation dataset for early stopping
            epochs: Maximum number of training epochs (default: 200)
            lr: Learning rate (default: 0.001)
            patience: Early stopping patience (default: 20)
            device: Device to train on ('cpu' or 'cuda')
            eval_freq: Validation frequency in epochs (default: 1)

        Returns:
            self for method chaining
        """
        self.to(device)

        # Get training graph
        graph = train_dataset.get_graph()
        edge_index = graph.edge_index.to(device)

        # Get movie_id_map from dataset
        movie_id_map = train_dataset.movie_id_map

        # Optimizer
        optimizer = torch.optim.Adam(self.parameters(), lr=lr)

        # Early stopping state
        best_val_rmse = float('inf')
        best_epoch = 0
        patience_counter = 0
        best_state = None

        print(f"Training LightGCN: {self.num_users} users, {self.num_items} items, "
              f"{self.embedding_dim} dims, {self.n_layers} layers")
        print(f"  Device: {device}, Epochs: {epochs}, LR: {lr}, Patience: {patience}, Eval freq: {eval_freq}")

        for epoch in range(epochs):
            # Training
            self.train()
            optimizer.zero_grad()

            loss = self.compute_loss(edge_index, train_dataset.positives, movie_id_map)
            loss.backward()
            optimizer.step()

            # Validation (使用 eval_freq 参数控制频率)
            if val_dataset is not None and (epoch + 1) % eval_freq == 0:
                val_rmse = self._evaluate_val_rmse(val_dataset, device)

                print(f"  Epoch {epoch + 1}/{epochs}, Loss: {loss.item():.4f}, "
                      f"Val RMSE: {val_rmse:.4f}")

                # Early stopping check
                if val_rmse < best_val_rmse:
                    best_val_rmse = val_rmse
                    best_epoch = epoch
                    patience_counter = 0
                    # Save best state
                    best_state = {k: v.cpu().clone() for k, v in self.state_dict().items()}
                else:
                    patience_counter += 1
                    if patience_counter >= patience:
                        print(f"  Early stopping at epoch {epoch + 1}")
                        break
            elif (epoch + 1) % 5 == 0:
                print(f"  Epoch {epoch + 1}/{epochs}, Loss: {loss.item():.4f}")

        # Restore best state
        if best_state is not None:
            self.load_state_dict(best_state)
            print(f"  Restored best model from epoch {best_epoch + 1}")

        # Final forward pass to compute final embeddings
        self.eval()
        with torch.no_grad():
            self.forward(edge_index)

        self.is_fitted = True
        print(f"Training complete. Best val RMSE: {best_val_rmse:.4f}")

        return self

    def _evaluate_val_rmse(self, val_dataset, device: str) -> float:
        """Compute validation RMSE."""
        self.eval()

        # Get validation graph
        graph = val_dataset.get_graph()
        edge_index = graph.edge_index.to(device)

        # Forward pass
        with torch.no_grad():
            user_embeddings, item_embeddings = self.forward(edge_index)

        # Collect predictions
        val_df = val_dataset.positives
        movie_id_map = val_dataset.movie_id_map

        preds = []
        targets = []

        for _, row in val_df.iterrows():
            user_id = int(row['UserID']) - 1
            movie_id = movie_id_map[int(row['MovieID'])]
            rating = float(row['Rating'])

            user_emb = user_embeddings[user_id]
            item_emb = item_embeddings[movie_id]

            score = torch.dot(user_emb, item_emb)
            pred = 3.0 + 0.4 * score
            pred = torch.clamp(pred, MIN_RATING, MAX_RATING)

            preds.append(pred.item())
            targets.append(rating)

        # Compute RMSE
        preds = torch.tensor(preds)
        targets = torch.tensor(targets)
        rmse = torch.sqrt(F.mse_loss(preds, targets))

        return rmse.item()

    def evaluate_rating(self, test_df: pd.DataFrame,
                       evaluator: Evaluator,
                       movie_id_map: Dict[int, int] = None) -> Dict[str, float]:
        """Evaluate rating prediction metrics.

        Args:
            test_df: Test DataFrame with UserID, MovieID, Rating
            evaluator: Evaluator instance
            movie_id_map: Optional mapping from original movie ID to 0-indexed.
                          If provided, movie IDs will be mapped before prediction.

        Returns:
            Dict with 'rmse' and 'mae' keys
        """
        if not self.is_fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")

        y_true = []
        y_pred = []

        for _, row in test_df.iterrows():
            user_id = int(row['UserID']) - 1  # Convert to 0-indexed
            movie_id = int(row['MovieID'])
            rating = float(row['Rating'])

            # Map movie_id if movie_id_map is provided
            if movie_id_map is not None and movie_id in movie_id_map:
                movie_id = movie_id_map[movie_id]

            pred_rating = self.predict_rating(user_id, movie_id)
            y_true.append(rating)
            y_pred.append(pred_rating)

        y_true_t = torch.tensor(y_true, dtype=torch.float)
        y_pred_t = torch.tensor(y_pred, dtype=torch.float)

        return evaluator.evaluate_rating(y_true_t, y_pred_t)

    def evaluate_ranking(self, test_df: pd.DataFrame,
                        evaluator: Evaluator, k: int = 10,
                        movie_id_map: Dict[int, int] = None) -> Dict[str, float]:
        """Evaluate ranking metrics.

        For each user, get top-k recommendations and compare to ground truth.

        Args:
            test_df: Test DataFrame
            evaluator: Evaluator instance
            k: Number of recommendations
            movie_id_map: Optional mapping from original movie ID to 0-indexed.
                          Used to convert between original IDs and internal indices.

        Returns:
            Dict with precision@k, recall@k, ndcg@k, hit_rate@k
        """
        if not self.is_fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")

        # Build reverse mapping: index -> original movie_id
        if movie_id_map is not None:
            reverse_movie_map = {v: k for k, v in movie_id_map.items()}
        else:
            reverse_movie_map = {i: i for i in range(self.num_items)}

        # Build user -> ground truth mapping (using original movie IDs)
        user_ground_truth = {}

        for _, row in test_df.iterrows():
            user_id = int(row['UserID']) - 1  # Convert to 0-indexed
            movie_id = int(row['MovieID'])

            if user_id not in user_ground_truth:
                user_ground_truth[user_id] = []
            user_ground_truth[user_id].append(movie_id)

        # Get all item indices
        all_items = list(range(self.num_items))

        metrics_per_user = []

        for user_id, ground_truth in user_ground_truth.items():
            # Predict ratings for all items
            user_ids = [user_id] * len(all_items)
            preds = self.predict_batch(user_ids, all_items)

            # Get top-k (these are internal indices)
            top_k_indices = torch.topk(preds, k=min(k, len(all_items))).indices
            top_k_items_idx = [all_items[i] for i in top_k_indices.tolist()]

            # Convert internal indices to original movie IDs
            top_k_movie_ids = [reverse_movie_map.get(idx, idx) for idx in top_k_items_idx]

            # Evaluate
            recs = torch.tensor(top_k_movie_ids, dtype=torch.long)
            gt = torch.tensor(ground_truth, dtype=torch.long)

            user_metrics = evaluator.evaluate_user(recs, gt)
            metrics_per_user.append(user_metrics)

        if not metrics_per_user:
            return {f'precision@{k}': 0.0, f'recall@{k}': 0.0,
                    f'ndcg@{k}': 0.0, f'hit_rate@{k}': 0.0}

        # Average across users
        result = {}
        for key in metrics_per_user[0].keys():
            result[key] = np.mean([m[key] for m in metrics_per_user])

        return result

    def save(self, path: str):
        """Save model state dict to .pth file.

        Args:
            path: Path to save the model
        """
        state = {
            'state_dict': self.state_dict(),
            'num_users': self.num_users,
            'num_items': self.num_items,
            'embedding_dim': self.embedding_dim,
            'n_layers': self.n_layers,
            'node_dropout': self.node_dropout,
            'message_dropout': self.message_dropout,
            'final_user_embeddings': self.final_user_embeddings,
            'final_item_embeddings': self.final_item_embeddings,
            'is_fitted': self.is_fitted
        }
        torch.save(state, path)

    @classmethod
    def load(cls, path: str) -> 'LightGCN':
        """Load model from .pth file.

        Args:
            path: Path to the saved model

        Returns:
            Loaded LightGCN model
        """
        state = torch.load(path, map_location='cpu', weights_only=False)

        # Create model with saved config
        model = cls(
            num_users=state['num_users'],
            num_items=state['num_items'],
            embedding_dim=state['embedding_dim'],
            n_layers=state['n_layers'],
            node_dropout=state.get('node_dropout', 0.0),
            message_dropout=state.get('message_dropout', 0.0)
        )

        # Load state dict
        model.load_state_dict(state['state_dict'])

        # Restore other attributes
        model.final_user_embeddings = state.get('final_user_embeddings')
        model.final_item_embeddings = state.get('final_item_embeddings')
        model.is_fitted = state.get('is_fitted', False)

        return model
