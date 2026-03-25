#!/usr/bin/env python3
"""Train LightGCN model (Fast Config) - Optimized for speed.

Usage:
    python learning/train_lightgcn_fast.py --data-dir learning/ml-1m
"""

import argparse
import json
import time
import sys
from pathlib import Path
import torch

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from learning.data import MovieLensDataLoader, user_level_split
from learning.data.dataset import LightGCNDataset
from learning.models.lightgcn_model import LightGCN
from learning.evaluator import Evaluator
from learning.utils.constants import NUM_USERS


def train_lightgcn_fast(data_dir: str, output_path: str, results_path: str):
    """Train and evaluate LightGCN model with fast config."""
    print("=" * 50)
    print("LightGCN Training (Fast Config)")
    print("=" * 50)

    # [1/5] Load data
    print("\n[1/5] Loading MovieLens 1M...")
    loader = MovieLensDataLoader(data_dir)
    num_items = loader.num_movies
    print(f"  Users: {loader.num_users}")
    print(f"  Movies: {loader.num_movies}")
    print(f"  Ratings: {loader.num_ratings}")

    # [2/5] Split data
    print("\n[2/5] Splitting data (user-level 8:1:1)...")
    train_df, val_df, test_df = user_level_split(loader.ratings)
    print(f"  Train: {len(train_df)} ({len(train_df)/len(loader.ratings):.1%})")
    print(f"  Val: {len(val_df)} ({len(val_df)/len(loader.ratings):.1%})")
    print(f"  Test: {len(test_df)} ({len(test_df)/len(loader.ratings):.1%})")

    # [3/5] Create datasets
    print("\n[3/5] Creating LightGCN datasets...")
    train_dataset = LightGCNDataset(data_dir, train_df)
    val_dataset = LightGCNDataset(data_dir, val_df) if len(val_df) > 0 else None

    # [4/5] Train with FAST config
    print("\n[4/5] Training LightGCN (Fast Config)...")
    print("  Config: embedding_dim=64, n_layers=3, lr=0.005, epochs=50")
    print("  Early stopping: patience=5, monitor=val_rmse")  # 降低耐心值

    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"  Device: {device}")
    if device == 'cuda':
        print(f"  GPU: {torch.cuda.get_device_name(0)}")

    start_time = time.time()

    # Initialize model
    model = LightGCN(
        num_users=NUM_USERS,
        num_items=num_items,
        embedding_dim=64,
        n_layers=3,
        node_dropout=0.0,
        message_dropout=0.0
    )

    # Train with FAST config
    model.fit(
        train_dataset=train_dataset,
        val_dataset=val_dataset,
        epochs=50,           # 减少到 50
        lr=0.005,            # 增加到 0.005
        patience=5,          # 减少到 5
        eval_freq=1,         # 每轮都验证 (早停更快)
        device=device
    )

    train_time = time.time() - start_time
    print(f"  Training time: {train_time:.1f}s")

    # [5/5] Evaluate
    print("\n[5/5] Evaluating...")
    evaluator = Evaluator(k=10)

    # Rating prediction metrics
    print("  Computing rating metrics...")
    rating_metrics = model.evaluate_rating(test_df, evaluator)

    # Ranking metrics
    print("  Computing ranking metrics...")
    ranking_metrics = model.evaluate_ranking(test_df, evaluator, k=10)

    # Combine results
    results = {
        'model': 'LightGCN',
        'embedding_dim': 64,
        'n_layers': 3,
        'train_time': train_time,
        **rating_metrics,
        **ranking_metrics
    }

    print("\n[6/6] Saving...")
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
    parser = argparse.ArgumentParser(description='Train LightGCN (Fast)')
    parser.add_argument('--data-dir', default='learning/ml-1m')
    parser.add_argument('--output', default='models/lightgcn_model.pth')
    parser.add_argument('--results', default='results/lightgcn_results.json')
    args = parser.parse_args()

    train_lightgcn_fast(args.data_dir, args.output, args.results)
