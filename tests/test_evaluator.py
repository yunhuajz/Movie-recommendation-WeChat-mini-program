import pytest
import torch
from learning.evaluator import Evaluator


class TestEvaluator:
    def test_rmse(self):
        evaluator = Evaluator(k=10)
        y_true = torch.tensor([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = torch.tensor([1.0, 2.0, 3.0, 4.0, 5.0])
        rmse = evaluator.rmse(y_true, y_pred)
        assert rmse == pytest.approx(0.0, abs=1e-6)

        y_pred = torch.tensor([2.0, 2.0, 3.0, 4.0, 4.0])
        rmse = evaluator.rmse(y_true, y_pred)
        expected = torch.sqrt(torch.tensor(2.0 / 5.0)).item()
        assert rmse == pytest.approx(expected, abs=1e-6)

    def test_mae(self):
        evaluator = Evaluator(k=10)
        y_true = torch.tensor([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = torch.tensor([2.0, 2.0, 4.0, 4.0, 4.0])
        mae = evaluator.mae(y_true, y_pred)
        expected = 3.0 / 5.0  # Total error: |1-2| + |2-2| + |3-4| + |4-4| + |5-4| = 1 + 0 + 1 + 0 + 1 = 3
        assert mae == pytest.approx(expected, abs=1e-6)

    def test_precision_at_k_perfect(self):
        evaluator = Evaluator(k=3)
        # All top-3 are relevant
        recommendations = torch.tensor([1, 2, 3])
        ground_truth = torch.tensor([1, 2, 3, 4, 5])
        precision = evaluator.precision_at_k(recommendations, ground_truth)
        assert precision == 1.0

    def test_precision_at_k_partial(self):
        evaluator = Evaluator(k=4)
        # 2 out of 4 are relevant
        recommendations = torch.tensor([1, 2, 10, 11])
        ground_truth = torch.tensor([1, 2, 3, 4, 5])
        precision = evaluator.precision_at_k(recommendations, ground_truth)
        assert precision == 0.5

    def test_recall_at_k_perfect(self):
        evaluator = Evaluator(k=5)
        # All relevant items found
        recommendations = torch.tensor([1, 2, 3, 4, 5])
        ground_truth = torch.tensor([1, 2, 3, 4, 5])
        recall = evaluator.recall_at_k(recommendations, ground_truth)
        assert recall == 1.0

    def test_recall_at_k_partial(self):
        evaluator = Evaluator(k=3)
        # 3 out of 5 relevant found
        recommendations = torch.tensor([1, 2, 3])
        ground_truth = torch.tensor([1, 2, 3, 4, 5])
        recall = evaluator.recall_at_k(recommendations, ground_truth)
        assert recall == 0.6

    def test_ndcg_at_k_perfect(self):
        evaluator = Evaluator(k=5)
        # Perfect ranking: all relevant at top
        recommendations = torch.tensor([1, 2, 3, 4, 5])
        ground_truth = torch.tensor([1, 2, 3, 4, 5])
        ndcg = evaluator.ndcg_at_k(recommendations, ground_truth)
        assert ndcg == pytest.approx(1.0, abs=1e-6)

    def test_ndcg_at_k_zero(self):
        evaluator = Evaluator(k=5)
        # No relevant items
        recommendations = torch.tensor([10, 11, 12, 13, 14])
        ground_truth = torch.tensor([1, 2, 3, 4, 5])
        ndcg = evaluator.ndcg_at_k(recommendations, ground_truth)
        assert ndcg == 0.0

    def test_ndcg_order_matters(self):
        evaluator = Evaluator(k=3)
        ground_truth = torch.tensor([1, 2, 3])

        # Better ranking: more relevant items at top
        good_recs = torch.tensor([1, 2, 10])
        bad_recs = torch.tensor([10, 1, 2])

        good_ndcg = evaluator.ndcg_at_k(good_recs, ground_truth)
        bad_ndcg = evaluator.ndcg_at_k(bad_recs, ground_truth)

        assert good_ndcg > bad_ndcg

    def test_hit_rate(self):
        evaluator = Evaluator(k=3)
        # At least one hit
        recommendations = torch.tensor([10, 2, 11])
        ground_truth = torch.tensor([1, 2, 3])
        hit_rate = evaluator.hit_rate_at_k(recommendations, ground_truth)
        assert hit_rate == 1.0

        # No hits
        recommendations = torch.tensor([10, 11, 12])
        hit_rate = evaluator.hit_rate_at_k(recommendations, ground_truth)
        assert hit_rate == 0.0

    def test_evaluate_rating(self):
        evaluator = Evaluator(k=10)
        y_true = torch.tensor([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = torch.tensor([2.0, 2.0, 3.0, 4.0, 4.0])

        results = evaluator.evaluate_rating(y_true, y_pred)
        assert 'rmse' in results
        assert 'mae' in results

    def test_evaluate_user(self):
        evaluator = Evaluator(k=3)
        recommendations = torch.tensor([1, 2, 3])
        ground_truth = torch.tensor([1, 2, 4, 5])

        results = evaluator.evaluate_user(recommendations, ground_truth)
        assert 'precision@3' in results
        assert 'recall@3' in results
        assert 'ndcg@3' in results
        assert 'hit_rate@3' in results

    def test_evaluate_batch_rating(self):
        evaluator = Evaluator(k=10)
        predictions = {
            'ratings': torch.tensor([1.0, 2.0, 3.0, 4.0, 5.0]),
            'pred_ratings': torch.tensor([1.0, 2.0, 3.0, 4.0, 5.0])
        }
        results = evaluator.evaluate_batch(predictions)
        assert 'rmse' in results
        assert results['rmse'] == pytest.approx(0.0, abs=1e-6)

    def test_evaluate_batch_ranking(self):
        evaluator = Evaluator(k=3)
        predictions = {
            'recommendations': torch.tensor([[1, 2, 3], [4, 5, 6]]),
            'ground_truth': [torch.tensor([1, 2]), torch.tensor([4, 7])]
        }
        results = evaluator.evaluate_batch(predictions)
        assert 'precision@3' in results
        assert 'recall@3' in results
