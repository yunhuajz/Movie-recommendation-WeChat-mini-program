---
phase: 02-svd-baseline
plan: 01
type: execute
wave: 1
depends_on: []
files_modified: [
  learning/models/svd_model.py,
  learning/train_svd.py,
  models/svd_model.pkl,
  results/svd_results.json,
  tests/test_svd.py
]
autonomous: true
requirements: [SVD-01, SVD-02, SVD-03, SVD-04]
must_haves:
  truths:
    - SVD model trains on MovieLens 1M training split and converges within 5 minutes
    - Model achieves reasonable RMSE (< 1.0) on test set
    - All four metrics (RMSE, Precision@10, Recall@10, NDCG@10) are computed and saved
    - Model is exportable via pickle for downstream Django API usage
  artifacts:
    - path: learning/models/svd_model.py
      exists: true
      lines: 100-150
    - path: learning/train_svd.py
      exists: true
      lines: 80-120
    - path: models/svd_model.pkl
      exists: true
      size_mb: < 50
    - path: results/svd_results.json
      exists: true
      contains: [rmse, precision@10, recall@10, ndcg@10]
---

<objective>
Implement SVD (Singular Value Decomposition) matrix factorization baseline using scikit-surprise library. Train on MovieLens 1M, evaluate with unified metrics, and export model for comparison with neural approaches.

Purpose: Establish a strong classical baseline that demonstrates the value of deep learning approaches (NCF, LightGCN) through quantitative comparison.

Output: Trained SVD model, evaluation results JSON, and pickle export for API integration.
</objective>

<execution_context>
@C:/Users/24841/.claude/get-shit-done/workflows/execute-plan.md
@C:/Users/24841/.claude/get-shit-done/templates/summary.md
</execution_context>

<context>
@.planning/STATE.md
@.planning/ROADMAP.md
@.planning/REQUIREMENTS.md
@.planning/phases/01-data-pipeline/01-SUMMARY.md

@learning/data/__init__.py
@learning/data/dataset.py
@learning/evaluator.py
@learning/data/splitter.py
</context>

<tasks>

<!-- ==================== WAVE 1: SVD MODEL IMPLEMENTATION ==================== -->

<task type="auto" tdd="true">
  <name>Task 1.1: Implement SVD model wrapper with scikit-surprise</name>
  <files>learning/models/svd_model.py, tests/test_svd.py</files>
  <read_first>learning/data/dataset.py, learning/data/splitter.py, learning/evaluator.py, .planning/phases/01-data-pipeline/01-SUMMARY.md</read_first>
  <behavior>
    Test 1: SVDModel can be instantiated with default hyperparameters (n_factors=50, n_epochs=20, lr_all=0.005, reg_all=0.02)
    Test 2: SVDModel.fit() accepts training DataFrame with columns [UserID, MovieID, Rating]
    Test 3: SVDModel.predict_rating(user_id, movie_id) returns float in range [1, 5]
    Test 4: SVDModel.predict_batch(user_ids, movie_ids) returns tensor of predictions
    Test 5: SVDModel can be pickled and unpickled with same predictions
  </behavior>
  <action>
    Implement SVD model wrapper:

    ```python
    import pickle
    import pandas as pd
    import torch
    from surprise import SVD, Dataset, Reader
    from surprise.model_selection import cross_validate
    from typing import Dict, List, Tuple, Optional, Union
    from pathlib import Path

    class SVDModel:
        """SVD Matrix Factorization model using scikit-surprise.

        Baseline recommendation model for rating prediction using matrix. Args:
            data_: Path to ml-1m directory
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

            # Initialize surprise SVD model
            self.model = SVD(
                n_factors=n_factors,
                n_epochs=n_epochs,
                lr_all=lr_all,
                reg_all=reg_all,
                random_state=42,
                verbose=True
            )
            self.is_fitted = False

        def fit(self, ratings_df: pd.DataFrame) -> 'SVDModel':
            """Train SVD on ratings DataFrame.

            Args:
                ratings_df: DataFrame with columns [UserID, MovieID, Rating]

            Returns:
                self for chaining
            """
            # Convert to surprise format
            reader = Reader(rating_scale=(1, 5))
            data = Dataset.load_from_df(
                ratings_df[['UserID', 'MovieID', 'Rating']],
                reader
            )
            trainset = data.build_full_trainset()

            # Train
            self.model.fit(trainset)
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

            # surprise uses inner ids, need to convert
            try:
                inner_uid = self.model.trainset.to_inner_uid(str(user_id))
                inner_iid = self.model.trainset.to_inner_iid(str(movie_id))
                pred = self.model.estimate(inner_uid, inner_iid)
            except:
                # Cold start - return global mean
                pred = self.model.trainset.global_mean

            # Clip to valid range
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

        def save(self, path: str):
            """Save model to pickle file."""
            with open(path, 'wb') as f:
                pickle.dump(self, f)

        @classmethod
        def load(cls, path: str) -> 'SVDModel':
            """Load model from pickle file."""
            with open(path, 'rb') as f:
                return pickle.load(f)
    ```
  </action>
  <verify>
    <automated>cd "D:/pycharm projects/YTCL1003-movierecommend" && python -m pytest tests/test_svd.py::TestSVDModel -x -v</automated>
  </verify>
  <done>SVD model wrapper implemented with fit/predict methods</done>
</task>

<task type="auto" tdd="true">
  <name>Task 1.2: Implement training script with validation</name>
  <files>learning/train_svd.py</files>
  <read_first>learning/models/svd_model.py, learning/data/splitter.py, learning/evaluator.py</read_first>
  <behavior>
    Test 1: DataLoader loads and splits data (80/10/10)
    Test 2: SVDModel trains within 5 minutes
    Test 3: Model saves to pickle file
    Test 4: Results JSON contains all required metrics
    Test 5: Training script exits with code 0
  </behavior>
  <action>
    Create training script:

    ```python
    #!/usr/bin/env python3
    """Train SVD model and evaluate.

    Usage:
        python learning/train_svd.py --data-dir learning/ml-1m --output models/svd_model.pkl
    """

    import argparse
    import json
    import pickle
    import time
    from pathlib import Path

    import pandas as pd
    from learning.data import MovieLensDataLoader, user_level_split
    from learning.models.svd_model import SVDModel
    from learning.evaluator import Evaluator


    def train_svd(data_dir: str, output_path: str, results_path: str):
        """Train and evaluate SVD model."""
        print("=" 50)
        print("SVD Baseline Training")
        print("=" 50)

        # Load data
        print("\n[1/5] Loading MovieLens 1M...")
        loader = MovieLensDataLoader(data_dir)
        print(f"  Users: {loader.num_users}")
        print(f"  Movies: {loader.num_movies}")
        print(f"  Ratings: {loader.num_ratings}")

        # Split
        print("\n[2/5] Splitting data (user-level 8:1:1)...")
        train_df, val_df, test_df = user_level_split(loader.ratings)
        print(f"  Train: {len(train_df)} ({len(train_df)/len(loader.ratings):.1%})")
        print(f"  Val: {len(val_df)} ({len(val_df)/len(loader.ratings):.1%})")
        print(f"  Test: {len(test_df)} ({len(test_df)/len(loader.ratings):.1%})")

        # Train
        print("\n[3/5] Training SVD model...")
        start_time = time.time()
        model = SVDModel(
            data_dir=data_dir,
            n_factors=50,
            n_epochs=20,
            lr_all=0.005,
            reg_all=0.02
        )
        model.fit(train_df)
        train_time = time.time() - start_time
        print(f"  Training time: {train_time:.1f}s")

        # Evaluate
        print("\n[4/5] Evaluating...")
        evaluator = Evaluator(k=10)

        # Rating prediction metrics
        print("  Computing rating metrics...")
        rating_metrics = model.evaluate_rating(test_df, evaluator)

        # Ranking metrics
        print("  Computing ranking metrics...")
        ranking_metrics = model.evaluate_ranking(test_df, evaluator, k=10)

        # Combine results
        results = {
            'model': 'SVD',
            'n_factors': 50,
            'n_epochs': 20,
            'train_time': train_time,
            **rating_metrics,
            **ranking_metrics
        }

        print("\n[5/5] Saving...")
        # Save model
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'wb') as f:
            pickle.dump(model, f)
        print(f"  Model: {output_path}")

        # Save results
        Path(results_path).parent.mkdir(parents=True, exist_ok=True)
        with open(results_path, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"  Results: {results_path}")

        # Print report
        print("\n" + "=" 50)
        print("Results")
        print("=" 50)
        evaluator.print_report(results)

        return results


    if __name__ == '__main__':
        parser = argparse.ArgumentParser(description='Train SVD model')
        parser.add_argument('--data-dir', default='learning/ml-1m')
        parser.add_argument('--output', default='models/svd_model.pkl')
        parser.add_argument('--results', default='results/svd_results.json')
        args = parser.parse_args()

        train_svd(args.data_dir, args.output, args.results)
    ```
  </action>
  <verify>
    <automated>cd "D:/pycharm projects/YTCL1003-movierecommend" && python learning/train_svd.py --data-dir learning/ml-1m --output models/svd_model.pkl --results results/svd_results.json</automated>
  </verify>
  <done>Training script runs and produces model.pkl and results.json</done>
</task>

<task type="auto" tdd="true">
  <name>Task 1.3: Implement evaluation methods for SVD</name>
  <files>learning/models/svd_model.py (update)</files>
  <read_first>learning/evaluator.py, learning/data/dataset.py</read_first>
  <behavior>
    Test 1: evaluate_rating returns dict with rmse and mae
    Test 2: evaluate_ranking returns dict with precision@10, recall@10, ndcg@10, hit_rate@10
    Test 3: Predictions are in valid range [1, 5]
    Test 4: Ranking evaluation uses top-10 recommendations per user
  </behavior>
  <action>
    Add evaluation methods to SVDModel:

    ```python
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

            import torch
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
            all_movies = test_df['MovieID'].unique()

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
                import torch
                recs = torch.tensor(top_k, dtype=torch.long)
                gt = torch.tensor(ground_truth, dtype=torch.long)

                user_metrics = evaluator.evaluate_user(recs, gt)
                metrics_per_user.append(user_metrics)

            # Average across users
            import numpy as np
            result = {}
            for key in metrics_per_user[0].keys():
                result[key] = np.mean([m[key] for m in metrics_per_user])

            return result
    ```
  </action>
  <verify>
    <automated>cd "D:/pycharm projects/YTCL1003-movierecommend" && python -c "from learning.models.svd_model import SVDModel; print('Import OK')" && python -m pytest tests/test_svd.py -x -v</automated>
  </verify>
  <done>Evaluation methods implemented, tests pass</done>
</task>

<task type="auto">
  <name>Task 1.4: Run full training and verify results</name>
  <files>models/svd_model.pkl, results/svd_results.json</files>
  <read_first>learning/train_svd.py</read_first>
  <action>
    Execute full training pipeline:

    ```bash
    cd "D:/pycharm projects/YTCL1003-movierecommend"

    # Install scikit-surprise if needed
    pip install scikit-surprise

    # Run training
    python learning/train_svd.py \
        --data-dir learning/ml-1m \
        --output models/svd_model.pkl \
        --results results/svd_results.json
    ```

    Verify outputs:
    - models/svd_model.pkl exists (size ~5-10 MB)
    - results/svd_results.json contains all metrics
    - Training time < 5 minutes
  </action>
  <verify>
    <automated>cd "D:/pycharm projects/YTCL1003-movierecommend" && cat results/svd_results.json | python -m json.tool</automated>
  </verify>
  <done>SVD model trained and evaluated, results saved</done>
</task>

</tasks>

<verification>
1. **SVD-01 (Model Implementation)**
   - [ ] SVDModel class exists with surprise.SVD backend
   - [ ] Hyperparameters configurable (n_factors, n_epochs, lr_all, reg_all)
   - [ ] Tests: `pytest tests/test_svd.py -x` passes

2. **SVD-02 (Training)**
   - [ ] Model trains on train_df within 5 minutes
   - [ ] Validation split available for hyperparameter tuning
   - [ ] Training convergence achieved (decreasing RMSE)

3. **SVD-03 (Evaluation)**
   - [ ] Rating metrics: RMSE, MAE computed on test set
   - [ ] Ranking metrics: Precision@10, Recall@10, NDCG@10, HitRate@10
   - [ ] Results JSON contains all 6 metrics

4. **SVD-04 (Export)**
   - [ ] Model pickle export successful
   - [ ] Pickle file < 50 MB
   - [ ] Can load and predict: `pickle.load(open('models/svd_model.pkl', 'rb'))`

5. **Integration**
   - [ ] Uses Phase 1 data pipeline (MovieLensDataLoader, user_level_split, Evaluator)
   - [ ] No data leakage (test set only used for final evaluation)
</verification>

<success_criteria>
1. SVD model trains successfully in < 5 minutes on MovieLens 1M training split
2. Test RMSE < 1.0 (reasonable baseline for rating prediction)
3. All four ranking metrics computed at K=10
4. Model pickle export < 50 MB for API deployment
5. Results JSON contains model config, training time, and all metrics
6. Ready for comparison with NCF and LightGCN in Phase 5
</success_criteria>

<output>
After completion, create `.planning/phases/02-svd-baseline/02-SUMMARY.md` documenting:
- Model architecture (factors=50, epochs=20)
- Training time and convergence
- Final metrics on test set
- Pickle file location and size
- Usage example for API integration
</output>
