#!/usr/bin/env python3
"""Train SVD model and evaluate.

Usage:
    python learning/train_svd.py --data-dir learning/ml-1m --output models/svd_model.pkl
"""

import argparse
import json
import time
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from learning.data import MovieLensDataLoader, user_level_split
from learning.models.svd_model import SVDModel
from learning.evaluator import Evaluator


def train_svd(data_dir: str, output_path: str, results_path: str):
    """Train and evaluate SVD model."""
    print("=" * 50)
    print("SVD Baseline Training")
    print("=" * 50)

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
    model.save(output_path)
    print(f"  Model: {output_path}")

    # Save results
    Path(results_path).parent.mkdir(parents=True, exist_ok=True)
    with open(results_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"  Results: {results_path}")

    # Print report
    print("\n" + "=" * 50)
    print("Results")
    print("=" * 50)
    evaluator.print_report(results)

    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Train SVD model')
    parser.add_argument('--data-dir', default='learning/ml-1m')
    parser.add_argument('--output', default='models/svd_model.pkl')
    parser.add_argument('--results', default='results/svd_results.json')
    args = parser.parse_args()

    train_svd(args.data_dir, args.output, args.results)
