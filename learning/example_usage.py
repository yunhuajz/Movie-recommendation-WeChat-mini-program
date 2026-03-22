"""Example usage of the data pipeline.

This script demonstrates how to use the data loading, splitting,
and evaluation infrastructure for all three models.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import torch

from learning.data import MovieLensDataLoader, MovieLensDataset
from learning.data import NCFDataset, LightGCNDataset
from learning.data import user_level_split
from learning.graph_builder import build_bipartite_graph
from learning.evaluator import Evaluator


def main():
    # Configuration
    data_dir = Path(__file__).parent / 'ml-1m'
    print(f"Loading data from: {data_dir}")

    # Step 1: Load data
    print("\n=== Step 1: Loading MovieLens 1M ===")
    loader = MovieLensDataLoader(data_dir)
    print(f"Users: {loader.num_users}")
    print(f"Movies: {loader.num_movies}")
    print(f"Ratings: {loader.num_ratings}")

    # Step 2: User-level stratified split
    print("\n=== Step 2: Splitting Data (8:1:1) ===")
    ratings = loader.ratings
    train_df, val_df, test_df = user_level_split(ratings)
    print(f"Train: {len(train_df)} ratings ({len(train_df)/len(ratings):.1%})")
    print(f"Val:   {len(val_df)} ratings ({len(val_df)/len(ratings):.1%})")
    print(f"Test:  {len(test_df)} ratings ({len(test_df)/len(ratings):.1%})")

    # Verify no user overlap
    train_users = set(train_df['UserID'].unique())
    test_users = set(test_df['UserID'].unique())
    assert len(train_users & test_users) == 0, "Data leakage detected!"
    print("OK: No user overlap between splits")

    # Step 3: Create datasets
    print("\n=== Step 3: Creating Datasets ===")

    # For SVD: Basic rating dataset
    train_dataset_svd = MovieLensDataset(data_dir, train_df)
    print(f"SVD Train Dataset: {len(train_dataset_svd)} samples")

    # For NCF: With negative sampling (4:1)
    train_dataset_ncf = NCFDataset(data_dir, train_df, num_negatives=4)
    print(f"NCF Train Dataset: {len(train_dataset_ncf)} positive samples")
    sample_ncf = train_dataset_ncf[0]
    print(f"  Sample: user={sample_ncf['user']}, pos_item={sample_ncf['pos_item']}, neg_items={sample_ncf['neg_items']}")

    # For LightGCN: Graph-based with negative sampling
    train_dataset_lightgcn = LightGCNDataset(data_dir, train_df, num_negatives=4)
    print(f"LightGCN Train Dataset: {len(train_dataset_lightgcn)} positive samples")
    graph = train_dataset_lightgcn.get_graph()
    print(f"  Graph: {graph.num_nodes} nodes, {graph.edge_index.shape[1]} edges")

    # Step 4: Build bipartite graph
    print("\n=== Step 4: Building Bipartite Graph ===")
    graph = build_bipartite_graph(train_df, data_dir, num_users=6040)
    print(f"Graph Structure:")
    print(f"  Total nodes: {graph.num_nodes} (users 0-6039, items 6040-{graph.num_nodes-1})")
    print(f"  Edges: {graph.edge_index.shape[1]} (undirected)")
    print(f"  Edge attributes (ratings): {graph.edge_attr.shape}")

    # Step 5: Evaluation example
    print("\n=== Step 5: Evaluation Example ===")
    evaluator = Evaluator(k=10)

    # Example: Perfect predictions
    y_true = torch.tensor([1.0, 2.0, 3.0, 4.0, 5.0])
    y_pred = torch.tensor([1.0, 2.0, 3.0, 4.0, 5.0])
    rating_metrics = evaluator.evaluate_rating(y_true, y_pred)
    print(f"Rating Metrics (Perfect): RMSE={rating_metrics['rmse']:.4f}")

    # Example: Ranking metrics
    recommendations = torch.tensor([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    ground_truth = torch.tensor([1, 2, 3, 11, 12])
    ranking_metrics = evaluator.evaluate_user(recommendations, ground_truth)
    print(f"Ranking Metrics (K=10):")
    print(f"  Precision@10: {ranking_metrics['precision@10']:.4f}")
    print(f"  Recall@10: {ranking_metrics['recall@10']:.4f}")
    print(f"  NDCG@10: {ranking_metrics['ndcg@10']:.4f}")

    print("\n=== Pipeline Complete ===")
    print("All components working correctly!")


if __name__ == '__main__':
    main()
