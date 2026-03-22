"""Unified evaluation metrics for recommendation models."""

import torch
import torch.nn.functional as F
from typing import Dict, List, Optional, Union
import numpy as np

from .utils.constants import DEFAULT_K


class Evaluator:
    """Unified evaluation metrics for recommendation models.

    Supports both rating prediction (RMSE) and ranking metrics (Precision@K,
    Recall@K, NDCG@K) for fair comparison across SVD, NCF, and LightGCN.

    Args:
        k: Number of recommendations to consider for ranking metrics (default: 10)
    """

    def __init__(self, k: int = DEFAULT_K):
        self.k = k

    def rmse(self, y_true: torch.Tensor, y_pred: torch.Tensor) -> float:
        """Root Mean Square Error for rating prediction.

        Args:
            y_true: Ground truth ratings
            y_pred: Predicted ratings

        Returns:
            RMSE value (lower is better)
        """
        return torch.sqrt(F.mse_loss(y_pred, y_true)).item()

    def mae(self, y_true: torch.Tensor, y_pred: torch.Tensor) -> float:
        """Mean Absolute Error for rating prediction.

        Args:
            y_true: Ground truth ratings
            y_pred: Predicted ratings

        Returns:
            MAE value (lower is better)
        """
        return F.l1_loss(y_pred, y_true).item()

    def precision_at_k(self, recommendations: torch.Tensor,
                      ground_truth: torch.Tensor) -> float:
        """Precision@K: proportion of relevant items in top-K recommendations.

        Args:
            recommendations: Tensor of shape (k,) with recommended item IDs
            ground_truth: Tensor of relevant item IDs for the user

        Returns:
            Precision@K value (0 to 1, higher is better)
        """
        if len(ground_truth) == 0:
            return 0.0

        # Count hits in top-K
        hits = (recommendations.unsqueeze(1) == ground_truth).any(dim=1).sum().item()
        return hits / min(self.k, len(recommendations))

    def recall_at_k(self, recommendations: torch.Tensor,
                   ground_truth: torch.Tensor) -> float:
        """Recall@K: proportion of relevant items found in top-K recommendations.

        Args:
            recommendations: Tensor of shape (k,) with recommended item IDs
            ground_truth: Tensor of relevant item IDs for the user

        Returns:
            Recall@K value (0 to 1, higher is better)
        """
        if len(ground_truth) == 0:
            return 0.0

        # Count how many ground truth items appear in recommendations
        hits = (recommendations.unsqueeze(1) == ground_truth).any(dim=1).sum().item()
        return hits / len(ground_truth)

    def dcg_at_k(self, relevances: torch.Tensor) -> float:
        """Discounted Cumulative Gain at K.

        DCG = sum(rel_i / log2(i + 2)) for i in [0, k-1]

        Args:
            relevances: Binary tensor indicating relevance (1 if relevant, 0 otherwise)

        Returns:
            DCG value
        """
        positions = torch.arange(1, len(relevances) + 1, dtype=torch.float)
        discounts = torch.log2(positions + 1)
        return (relevances.float() / discounts).sum().item()

    def ndcg_at_k(self, recommendations: torch.Tensor,
                 ground_truth: torch.Tensor) -> float:
        """Normalized Discounted Cumulative Gain at K.

        NDCG = DCG / IDCG where IDCG is the ideal DCG (perfect ranking).

        Args:
            recommendations: Tensor of shape (k,) with recommended item IDs
            ground_truth: Tensor of relevant item IDs for the user

        Returns:
            NDCG@K value (0 to 1, higher is better)
        """
        if len(ground_truth) == 0:
            return 0.0

        # Compute relevance vector (1 if recommended item is in ground truth)
        relevances = (recommendations.unsqueeze(1) == ground_truth).any(dim=1).float()

        # Compute DCG
        dcg = self.dcg_at_k(relevances[:self.k])

        # Compute IDCG (ideal ranking: all relevant items at top)
        num_relevant = min(len(ground_truth), self.k)
        ideal_relevances = torch.ones(num_relevant)
        idcg = self.dcg_at_k(ideal_relevances)

        return dcg / idcg if idcg > 0 else 0.0

    def hit_rate_at_k(self, recommendations: torch.Tensor,
                     ground_truth: torch.Tensor) -> float:
        """Hit Rate@K: 1 if any relevant item in top-K, 0 otherwise.

        Args:
            recommendations: Tensor of shape (k,) with recommended item IDs
            ground_truth: Tensor of relevant item IDs for the user

        Returns:
            Hit rate (0 or 1)
        """
        if len(ground_truth) == 0:
            return 0.0

        hits = (recommendations.unsqueeze(1) == ground_truth).any()
        return 1.0 if hits.item() else 0.0

    def evaluate_user(self, recommendations: torch.Tensor,
                     ground_truth: torch.Tensor) -> Dict[str, float]:
        """Evaluate all ranking metrics for a single user.

        Args:
            recommendations: Tensor of shape (k,) with recommended item IDs
            ground_truth: Tensor of relevant item IDs for the user

        Returns:
            Dict with precision@k, recall@k, ndcg@k, hit_rate@k
        """
        return {
            f'precision@{self.k}': self.precision_at_k(recommendations, ground_truth),
            f'recall@{self.k}': self.recall_at_k(recommendations, ground_truth),
            f'ndcg@{self.k}': self.ndcg_at_k(recommendations, ground_truth),
            f'hit_rate@{self.k}': self.hit_rate_at_k(recommendations, ground_truth)
        }

    def evaluate_rating(self, y_true: torch.Tensor,
                       y_pred: torch.Tensor) -> Dict[str, float]:
        """Evaluate rating prediction metrics.

        Args:
            y_true: Ground truth ratings
            y_pred: Predicted ratings

        Returns:
            Dict with rmse, mae
        """
        return {
            'rmse': self.rmse(y_true, y_pred),
            'mae': self.mae(y_true, y_pred)
        }

    def evaluate_batch(self, predictions: Dict[str, torch.Tensor]) -> Dict[str, float]:
        """Evaluate a batch of predictions.

        Args:
            predictions: Dict containing:
                - 'ratings' and 'pred_ratings' for rating metrics
                - 'recommendations' and 'ground_truth' for ranking metrics

        Returns:
            Dict with computed metrics
        """
        results = {}

        # Rating prediction metrics
        if 'ratings' in predictions and 'pred_ratings' in predictions:
            results.update(self.evaluate_rating(
                predictions['ratings'],
                predictions['pred_ratings']
            ))

        # Ranking metrics
        if 'recommendations' in predictions and 'ground_truth' in predictions:
            recs = predictions['recommendations']
            gt = predictions['ground_truth']

            # Handle batched inputs
            if recs.dim() == 2:  # (batch_size, k)
                batch_metrics = []
                for i in range(recs.shape[0]):
                    batch_metrics.append(self.evaluate_user(recs[i], gt[i]))

                # Average across batch
                for key in batch_metrics[0].keys():
                    results[key] = np.mean([m[key] for m in batch_metrics])
            else:  # Single user
                results.update(self.evaluate_user(recs, gt))

        return results

    def print_report(self, results: Dict[str, float]) -> None:
        """Print a formatted evaluation report."""
        print("=" * 40)
        print("Evaluation Report")
        print("=" * 40)
        for metric, value in sorted(results.items()):
            if isinstance(value, float):
                print(f"{metric:20s}: {value:.4f}")
            elif isinstance(value, int):
                print(f"{metric:20s}: {value}")
            else:
                print(f"{metric:20s}: {value}")
        print("=" * 40)
