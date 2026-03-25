"""NCF (Neural Collaborative Filtering) model with NeuMF architecture.

Implements the Neural Matrix Factorization (NeuMF) model combining:
- GMF (Generalized Matrix Factorization): Linear interactions via element-wise product
- MLP (Multi-Layer Perceptron): Non-linear interactions via deep neural network

Reference: He et al. "Neural Collaborative Filtering" (WWW 2017)
"""

import pickle
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
from typing import Dict, List, Tuple, Optional
from pathlib import Path

from learning.evaluator import Evaluator
from learning.data.data_loader import MovieLensDataLoader
from learning.utils.constants import (
    NUM_USERS, NUM_UNIQUE_MOVIES, DEFAULT_EMBEDDING_DIM,
    MIN_RATING, MAX_RATING, NEGATIVE_SAMPLE_RATIO, IMPLICIT_THRESHOLD
)


class NCFModel(nn.Module):
    """Neural Collaborative Filtering model with NeuMF architecture.

    Combines GMF (element-wise product) and MLP (deep layers) branches for
    learning user-item interactions. Final prediction is a weighted combination
    of both branches.

    Args:
        num_users: Number of unique users (default: 6040 for MovieLens 1M)
        num_items: Number of unique items (default: 3706 for MovieLens 1M)
        embedding_dim: Dimension of embedding layers (default: 64)
        mlp_layers: List of MLP hidden layer sizes (default: [64, 32, 16])
    """

    def __init__(self, num_users: int = NUM_USERS, num_items: int = NUM_UNIQUE_MOVIES,
                 embedding_dim: int = DEFAULT_EMBEDDING_DIM,
                 mlp_layers: List[int] = None):
        super(NCFModel, self).__init__()

        self.num_users = num_users
        self.num_items = num_items
        self.embedding_dim = embedding_dim
        self.mlp_layers = mlp_layers if mlp_layers is not None else [64, 32, 16]

        # GMF branch embeddings
        self.user_embedding_gmf = nn.Embedding(num_users, embedding_dim)
        self.item_embedding_gmf = nn.Embedding(num_items, embedding_dim)

        # MLP branch embeddings
        self.user_embedding_mlp = nn.Embedding(num_users, embedding_dim)
        self.item_embedding_mlp = nn.Embedding(num_items, embedding_dim)

        # MLP layers: input is concatenated user+item embeddings (2 * embedding_dim)
        mlp_input_dim = 2 * embedding_dim
        mlp_modules = []
        for layer_size in self.mlp_layers:
            mlp_modules.append(nn.Linear(mlp_input_dim, layer_size))
            mlp_modules.append(nn.ReLU())
            mlp_input_dim = layer_size
        self.mlp = nn.Sequential(*mlp_modules)

        # Final prediction layer: concatenates GMF (embedding_dim) + MLP (last layer)
        final_input_dim = embedding_dim + self.mlp_layers[-1]
        self.output_layer = nn.Linear(final_input_dim, 1)

        # Initialize weights
        self._init_weights()

        # Training state
        self.is_fitted = False
        self.user_id_map = {}
        self.item_id_map = {}
        self.reverse_user_map = {}
        self.reverse_item_map = {}
        self.global_mean = 3.0  # Default fallback rating

    def _init_weights(self):
        """Initialize weights using Xavier uniform initialization."""
        for module in self.modules():
            if isinstance(module, nn.Embedding):
                nn.init.xavier_uniform_(module.weight)
            elif isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                if module.bias is not None:
                    nn.init.zeros_(module.bias)

    def forward(self, user_indices: torch.Tensor,
                item_indices: torch.Tensor) -> torch.Tensor:
        """Forward pass through NeuMF architecture.

        Args:
            user_indices: Tensor of user indices (0-indexed)
            item_indices: Tensor of item indices (0-indexed)

        Returns:
            Predicted ratings in range [1, 5]
        """
        # GMF branch: element-wise product
        user_gmf = self.user_embedding_gmf(user_indices)
        item_gmf = self.item_embedding_gmf(item_indices)
        gmf_vector = user_gmf * item_gmf  # Element-wise product

        # MLP branch: concatenate and pass through layers
        user_mlp = self.user_embedding_mlp(user_indices)
        item_mlp = self.item_embedding_mlp(item_indices)
        mlp_input = torch.cat([user_mlp, item_mlp], dim=-1)
        mlp_vector = self.mlp(mlp_input)

        # Concatenate GMF and MLP outputs
        concat = torch.cat([gmf_vector, mlp_vector], dim=-1)

        # Final prediction
        output = self.output_layer(concat)
        # Ensure output is 1D: shape [batch_size, 1] -> [batch_size]
        output = output.view(-1)

        # Scale to [1, 5] rating range using sigmoid
        rating = MIN_RATING + (MAX_RATING - MIN_RATING) * torch.sigmoid(output)

        return rating

    def _create_mappings(self, ratings_df: pd.DataFrame, data_dir: str = None):
        """Create ID to index mappings from ratings DataFrame.

        Maps UserID to 0-indexed (user_id - 1) and MovieID using data_loader's movie_id_map.
        This ensures consistency with MovieLensDataset.
        """
        from learning.data.data_loader import MovieLensDataLoader

        if data_dir is None:
            data_dir = 'learning/ml-1m'  # Default fallback

        loader = MovieLensDataLoader(data_dir)
        movie_id_map = loader.get_movie_id_map()

        unique_users = ratings_df['UserID'].unique()
        unique_items = ratings_df['MovieID'].unique()

        # UserID: convert to 0-indexed (matching MovieLensDataset behavior)
        self.user_id_map = {uid: uid - 1 for uid in unique_users}
        # MovieID: use data_loader's mapping
        self.item_id_map = {mid: movie_id_map[mid] for mid in unique_items if mid in movie_id_map}

        self.reverse_user_map = {idx: uid for uid, idx in self.user_id_map.items()}
        self.reverse_item_map = {idx: iid for iid, idx in self.item_id_map.items()}

        return len(self.user_id_map), len(self.item_id_map)

    def set_full_mappings(self, full_ratings_df: pd.DataFrame):
        """Set mappings from full dataset for evaluation on held-out users.

        This should be called after fit() to enable evaluation on test users
        that weren't in the training set. For unseen users, predictions will
        return the global mean.
        """
        self._create_mappings(full_ratings_df)

    def fit(self, ratings_df: pd.DataFrame,
            val_df: Optional[pd.DataFrame] = None,
            data_dir: Optional[str] = None,
            full_ratings_df: Optional[pd.DataFrame] = None,
            epochs: int = 20,
            batch_size: int = 256,
            lr: float = 0.001,
            weight_decay: float = 1e-4,
            patience: int = 3,
            device: str = 'cpu') -> 'NCFModel':
        """Train NCF model on ratings DataFrame.

        Args:
            ratings_df: Training DataFrame with columns [UserID, MovieID, Rating]
            val_df: Optional validation DataFrame for early stopping
            data_dir: Path to data directory (needed for NCFDataset)
            full_ratings_df: Full dataset DataFrame for creating complete mappings.
                           If provided, mappings will include all users/items for evaluation.
            epochs: Number of training epochs
            batch_size: Batch size for training
            lr: Learning rate for Adam optimizer
            weight_decay: L2 regularization
            patience: Early stopping patience
            device: Device to train on ('cpu' or 'cuda')

        Returns:
            self for chaining
        """
        from torch.utils.data import DataLoader
        from learning.data.dataset import MovieLensDataset

        if data_dir is None:
            raise ValueError("data_dir is required for NCF training")

        # Create mappings from full dataset if provided, otherwise from training data
        mappings_df = full_ratings_df if full_ratings_df is not None else ratings_df
        self._create_mappings(mappings_df, data_dir)
        self.global_mean = ratings_df['Rating'].mean()

        # Get actual user/movie counts from the dataset
        num_unique_users = len(self.user_id_map)
        num_unique_items = len(self.item_id_map)

        # Update num_users and num_items to match actual counts
        self.num_users = num_unique_users
        self.num_items = num_unique_items

        # Re-initialize embeddings if sizes changed
        if self.user_embedding_gmf.num_embeddings != self.num_users:
            self.user_embedding_gmf = nn.Embedding(self.num_users, self.embedding_dim)
            self.user_embedding_mlp = nn.Embedding(self.num_users, self.embedding_dim)
            self.item_embedding_gmf = nn.Embedding(self.num_items, self.embedding_dim)
            self.item_embedding_mlp = nn.Embedding(self.num_items, self.embedding_dim)
            self._init_weights()

        # Move model to device before training
        self.to(device)

        # Create dataset for rating regression (not negative sampling)
        dataset = MovieLensDataset(data_dir, ratings_df)
        dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

        # Optimizer and loss
        optimizer = torch.optim.Adam(self.parameters(), lr=lr, weight_decay=weight_decay)
        criterion = nn.MSELoss()

        # Training loop
        print(f"Training NCF: {self.num_users} users, {self.num_items} items, "
              f"embedding_dim={self.embedding_dim}")

        best_val_loss = float('inf')
        best_epoch = 0
        patience_counter = 0
        best_state = None

        for epoch in range(epochs):
            self.train()
            epoch_loss = 0
            num_batches = 0

            for batch in dataloader:
                users, items, ratings = batch
                users = users.to(device)
                items = items.to(device)
                ratings = ratings.to(device)

                optimizer.zero_grad()

                # Predict ratings and compute MSE loss against true ratings
                predictions = self.forward(users, items)
                loss = criterion(predictions, ratings)

                loss.backward()
                optimizer.step()

                epoch_loss += loss.item()
                num_batches += 1

            avg_loss = epoch_loss / num_batches if num_batches > 0 else 0

            # Validation
            if val_df is not None:
                val_loss = self._compute_val_loss(val_df, criterion, device)
                if (epoch + 1) % 5 == 0 or epoch == 0:
                    print(f"  Epoch {epoch + 1}/{epochs}, Train Loss: {avg_loss:.4f}, "
                          f"Val Loss: {val_loss:.4f}")

                # Early stopping
                if val_loss < best_val_loss:
                    best_val_loss = val_loss
                    best_epoch = epoch
                    patience_counter = 0
                    # Save best model state
                    best_state = {k: v.cpu().clone() for k, v in self.state_dict().items()}
                else:
                    patience_counter += 1
                    if patience_counter >= patience:
                        print(f"  Early stopping at epoch {epoch + 1} (best: {best_epoch + 1})")
                        break
            else:
                if (epoch + 1) % 5 == 0 or epoch == 0:
                    print(f"  Epoch {epoch + 1}/{epochs}, Loss: {avg_loss:.4f}")

        # Restore best model
        if best_state is not None:
            self.load_state_dict(best_state)
            print(f"  Restored best model from epoch {best_epoch + 1}")

        self.is_fitted = True
        self.to('cpu')  # Move back to CPU for inference
        print(f"Training complete. {epochs} epochs, embedding_dim={self.embedding_dim}")
        return self

    def _compute_val_loss(self, val_df: pd.DataFrame,
                          criterion: nn.Module,
                          device: torch.device) -> float:
        """Compute validation loss using batch processing for efficiency."""
        self.eval()

        with torch.no_grad():
            # Convert validation data to tensors
            user_ids = []
            movie_ids = []
            ratings = []

            for _, row in val_df.iterrows():
                user_id = int(row['UserID'])
                movie_id = int(row['MovieID'])
                rating = float(row['Rating'])

                if user_id in self.user_id_map and movie_id in self.item_id_map:
                    user_idx = self.user_id_map[user_id]
                    item_idx = self.item_id_map[movie_id]
                    user_ids.append(user_idx)
                    movie_ids.append(item_idx)
                    ratings.append(rating)

            if len(user_ids) == 0:
                return float('inf')

            # Batch compute predictions
            user_tensor = torch.tensor(user_ids, dtype=torch.long).to(device)
            item_tensor = torch.tensor(movie_ids, dtype=torch.long).to(device)
            target_tensor = torch.tensor(ratings, dtype=torch.float).to(device)

            pred = self.forward(user_tensor, item_tensor)
            loss = criterion(pred, target_tensor)

        return loss.item()

    def predict_rating(self, user_id: int, movie_id: int) -> float:
        """Predict single rating.

        Args:
            user_id: User ID (original ID from dataset)
            movie_id: Movie ID (original ID from dataset)

        Returns:
            Predicted rating (1-5)
        """
        if not self.is_fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")

        # Handle unknown users/items (cold start)
        if user_id not in self.user_id_map or movie_id not in self.item_id_map:
            return float(np.clip(self.global_mean, MIN_RATING, MAX_RATING))

        user_idx = self.user_id_map[user_id]
        item_idx = self.item_id_map[movie_id]

        with torch.no_grad():
            user_tensor = torch.tensor([user_idx], dtype=torch.long)
            item_tensor = torch.tensor([item_idx], dtype=torch.long)
            pred = self.forward(user_tensor, item_tensor)
            return float(pred.item())

    def predict_batch(self, user_ids: List[int], movie_ids: List[int]) -> np.ndarray:
        """Predict ratings for batch of user-movie pairs.

        Args:
            user_ids: List of user IDs
            movie_ids: List of movie IDs

        Returns:
            Numpy array of predicted ratings
        """
        if not self.is_fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")

        # Handle cold start - filter out unknown users/items
        valid_pairs = []
        default_values = []

        for uid, mid in zip(user_ids, movie_ids):
            if uid not in self.user_id_map or mid not in self.item_id_map:
                default_values.append(float(np.clip(self.global_mean, MIN_RATING, MAX_RATING)))
            else:
                valid_pairs.append((self.user_id_map[uid], self.item_id_map[mid]))
                default_values.append(None)

        if not valid_pairs:
            return np.array(default_values, dtype=np.float32)

        # Batch prediction for valid pairs
        user_indices = [pair[0] for pair in valid_pairs]
        item_indices = [pair[1] for pair in valid_pairs]

        # Get device from model parameters
        device = next(self.parameters()).device

        with torch.no_grad():
            user_tensor = torch.tensor(user_indices, dtype=torch.long, device=device)
            item_tensor = torch.tensor(item_indices, dtype=torch.long, device=device)
            predictions = self.forward(user_tensor, item_tensor)
            # Convert to numpy for easier iteration
            predictions = predictions.cpu().numpy()

        # Merge default values with predictions
        result = []
        pred_idx = 0
        for default_val in default_values:
            if default_val is None:
                result.append(float(predictions[pred_idx]))
                pred_idx += 1
            else:
                result.append(default_val)

        return np.array(result, dtype=np.float32)

    def evaluate_rating(self, test_df: pd.DataFrame,
                       evaluator: Evaluator) -> Dict[str, float]:
        """Evaluate rating prediction metrics.

        Args:
            test_df: Test split with true ratings
            evaluator: Evaluator instance

        Returns:
            Dict with rmse, mae
        """
        y_true = []
        y_pred = []

        for _, row in test_df.iterrows():
            user_id = int(row['UserID'])
            movie_id = int(row['MovieID'])
            true_rating = float(row['Rating'])

            pred_rating = self.predict_rating(user_id, movie_id)
            y_true.append(true_rating)
            y_pred.append(pred_rating)

        y_true_t = torch.tensor(y_true, dtype=torch.float)
        y_pred_t = torch.tensor(y_pred, dtype=torch.float)

        return evaluator.evaluate_rating(y_true_t, y_pred_t)

    def evaluate_ranking(self, test_df: pd.DataFrame,
                        evaluator: Evaluator, k: int = 10) -> Dict[str, float]:
        """Evaluate ranking metrics.

        For each user, get top-k recommendations and compare to held-out items.

        Args:
            test_df: Test split
            evaluator: Evaluator instance
            k: Number of recommendations

        Returns:
            Dict with precision@k, recall@k, ndcg@k, hit_rate@k
        """
        # Build user -> ground truth mapping
        user_ground_truth = {}
        for _, row in test_df.iterrows():
            user_id = int(row['UserID'])
            movie_id = int(row['MovieID'])
            if user_id not in user_ground_truth:
                user_ground_truth[user_id] = []
            user_ground_truth[user_id].append(movie_id)

        # Get all unique movies for recommendation pool
        all_movies = list(self.item_id_map.keys())

        metrics_per_user = []

        for user_id, ground_truth in user_ground_truth.items():
            if user_id not in self.user_id_map:
                continue

            # Predict ratings for all movies
            predictions = []
            for movie_id in all_movies:
                pred = self.predict_rating(user_id, movie_id)
                predictions.append((movie_id, pred))

            # Get top-k
            predictions.sort(key=lambda x: x[1], reverse=True)
            top_k = [m for m, _ in predictions[:k]]

            # Evaluate
            recs = torch.tensor(top_k, dtype=torch.long)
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
        """Save model state dict and config.

        Args:
            path: Path to save checkpoint
        """
        checkpoint = {
            'state_dict': self.state_dict(),
            'config': {
                'num_users': self.num_users,
                'num_items': self.num_items,
                'embedding_dim': self.embedding_dim,
                'mlp_layers': self.mlp_layers,
            },
            'user_id_map': self.user_id_map,
            'item_id_map': self.item_id_map,
            'global_mean': self.global_mean,
            'is_fitted': self.is_fitted
        }
        torch.save(checkpoint, path)

    @classmethod
    def load(cls, path: str) -> 'NCFModel':
        """Load model from checkpoint.

        Args:
            path: Path to checkpoint file

        Returns:
            Loaded NCFModel instance
        """
        checkpoint = torch.load(path, map_location='cpu')
        config = checkpoint['config']

        model = cls(
            num_users=config['num_users'],
            num_items=config['num_items'],
            embedding_dim=config['embedding_dim'],
            mlp_layers=config['mlp_layers']
        )

        model.load_state_dict(checkpoint['state_dict'])
        model.user_id_map = checkpoint['user_id_map']
        model.item_id_map = checkpoint['item_id_map']
        model.global_mean = checkpoint['global_mean']
        model.is_fitted = checkpoint['is_fitted']

        return model
