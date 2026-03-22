"""SVD Matrix Factorization baseline model using pure NumPy."""

import pickle
import pandas as pd
import numpy as np
import torch
from typing import Dict, List, Tuple, Optional
from pathlib import Path

from learning.evaluator import Evaluator


class SVDModel:
    """SVD Matrix Factorization model using Stochastic Gradient Descent.

    Baseline recommendation model for rating prediction using matrix factorization.
    Implements Simon Funk's SVD approach with user and item biases.

    Args:
        data_dir: Path to ml-1m directory
        n_factors: Latent dimension (default: 50)
        n_epochs: Training epochs (default: 20)
        lr_all: Learning rate (default: 0.005)
        reg_all: Regularization (default: 0.02)
    """

    def __init__(self, data_dir: str, n_factors: int = 50,
                 n_epochs: int = 20, lr_all: float = 0.005,
                 reg_all: float = 0.02):
        self.data_dir = Path(data_dir)
        self.n_factors = n_factors
        self.n_epochs = n_epochs
        self.lr_all = lr_all
        self.reg_all = reg_all

        # Model parameters (initialized during fit)
        self.user_factors = None
        self.item_factors = None
        self.user_bias = None
        self.item_bias = None
        self.global_mean = None

        # Mapping dictionaries
        self.user_id_map = {}
        self.item_id_map = {}
        self.reverse_user_map = {}
        self.reverse_item_map = {}

        self.is_fitted = False

    def _create_mappings(self, ratings_df: pd.DataFrame):
        """Create ID to index mappings."""
        unique_users = ratings_df['UserID'].unique()
        unique_items = ratings_df['MovieID'].unique()

        self.user_id_map = {uid: idx for idx, uid in enumerate(unique_users)}
        self.item_id_map = {iid: idx for idx, iid in enumerate(unique_items)}
        self.reverse_user_map = {idx: uid for uid, idx in self.user_id_map.items()}
        self.reverse_item_map = {idx: iid for iid, idx in self.item_id_map.items()}

        return len(unique_users), len(unique_items)

    def fit(self, ratings_df: pd.DataFrame) -> 'SVDModel':
        """Train SVD on ratings DataFrame using SGD.

        Args:
            ratings_df: DataFrame with columns [UserID, MovieID, Rating]

        Returns:
            self for chaining
        """
        # Create mappings
        n_users, n_items = self._create_mappings(ratings_df)

        # Initialize parameters
        self.global_mean = ratings_df['Rating'].mean()
        self.user_factors = np.random.normal(0, 0.01, (n_users, self.n_factors))
        self.item_factors = np.random.normal(0, 0.01, (n_items, self.n_factors))
        self.user_bias = np.zeros(n_users)
        self.item_bias = np.zeros(n_items)

        # Prepare training data
        train_data = []
        for _, row in ratings_df.iterrows():
            user_idx = self.user_id_map[row['UserID']]
            item_idx = self.item_id_map[row['MovieID']]
            rating = row['Rating']
            train_data.append((user_idx, item_idx, rating))

        # Training loop
        print(f"Training SVD: {n_users} users, {n_items} items, {self.n_factors} factors")
        for epoch in range(self.n_epochs):
            np.random.shuffle(train_data)
            epoch_loss = 0

            for user_idx, item_idx, rating in train_data:
                # Predict
                pred = (self.global_mean +
                        self.user_bias[user_idx] +
                        self.item_bias[item_idx] +
                        np.dot(self.user_factors[user_idx], self.item_factors[item_idx]))

                # Error
                error = rating - pred
                epoch_loss += error ** 2

                # Update biases
                self.user_bias[user_idx] += self.lr_all * (error - self.reg_all * self.user_bias[user_idx])
                self.item_bias[item_idx] += self.lr_all * (error - self.reg_all * self.item_bias[item_idx])

                # Update factors
                user_factors_copy = self.user_factors[user_idx].copy()
                self.user_factors[user_idx] += self.lr_all * (error * self.item_factors[item_idx] - self.reg_all * self.user_factors[user_idx])
                self.item_factors[item_idx] += self.lr_all * (error * user_factors_copy - self.reg_all * self.item_factors[item_idx])

            rmse = np.sqrt(epoch_loss / len(train_data))
            if (epoch + 1) % 5 == 0 or epoch == 0:
                print(f"  Epoch {epoch + 1}/{self.n_epochs}, RMSE: {rmse:.4f}")

        self.is_fitted = True
        print(f"Training complete. {self.n_epochs} epochs, factors={self.n_factors}")
        return self

    def predict_rating(self, user_id: int, movie_id: int) -> float:
        """Predict single rating.

        Args:
            user_id: User ID
            movie_id: Movie ID

        Returns:
            Predicted rating (1-5)
        """
        if not self.is_fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")

        # Handle unknown users/items (cold start)
        if user_id not in self.user_id_map or movie_id not in self.item_id_map:
            return float(np.clip(self.global_mean, 1.0, 5.0))

        user_idx = self.user_id_map[user_id]
        item_idx = self.item_id_map[movie_id]

        pred = (self.global_mean +
                self.user_bias[user_idx] +
                self.item_bias[item_idx] +
                np.dot(self.user_factors[user_idx], self.item_factors[item_idx]))

        return float(np.clip(pred, 1.0, 5.0))

    def predict_batch(self, user_ids: List[int], movie_ids: List[int]) -> torch.Tensor:
        """Predict ratings for batch of user-movie pairs.

        Args:
            user_ids: List of user IDs
            movie_ids: List of movie IDs

        Returns:
            Tensor of predicted ratings
        """
        predictions = []
        for uid, mid in zip(user_ids, movie_ids):
            pred = self.predict_rating(uid, mid)
            predictions.append(pred)
        return torch.tensor(predictions, dtype=torch.float)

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
        """Save model to pickle file."""
        with open(path, 'wb') as f:
            pickle.dump(self, f)

    @classmethod
    def load(cls, path: str) -> 'SVDModel':
        """Load model from pickle file."""
        with open(path, 'rb') as f:
            return pickle.load(f)
