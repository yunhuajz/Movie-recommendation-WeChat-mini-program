import random
import torch
from torch.utils.data import Dataset
import pandas as pd
from typing import Dict, Set, List, Tuple, Optional
from pathlib import Path

from .data_loader import MovieLensDataLoader
from ..utils.constants import NEGATIVE_SAMPLE_RATIO, IMPLICIT_THRESHOLD


class MovieLensDataset(Dataset):
    """Basic dataset for rating prediction (used by SVD baseline).

    Returns (user_id, movie_id, rating) tuples.
    User and movie IDs are 0-indexed for embedding layers.

    Args:
        data_dir: Path to ml-1m directory
        ratings_df: DataFrame with ratings (from splitter)
    """

    def __init__(self, data_dir: str, ratings_df: pd.DataFrame):
        self.loader = MovieLensDataLoader(data_dir)
        self.ratings = ratings_df.reset_index(drop=True)
        self.movie_id_map = self.loader.get_movie_id_map()

    def __len__(self) -> int:
        return len(self.ratings)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        row = self.ratings.iloc[idx]
        # Convert to 0-indexed
        user_id = int(row['UserID']) - 1  # UserID starts at 1
        movie_id = self.movie_id_map[int(row['MovieID'])]
        rating = float(row['Rating'])

        return (
            torch.tensor(user_id, dtype=torch.long),
            torch.tensor(movie_id, dtype=torch.long),
            torch.tensor(rating, dtype=torch.float)
        )


class NCFDataset(Dataset):
    """Dataset with negative sampling for NCF model.

    For each positive interaction (rating >= threshold), samples 4 negative items.
    Returns (user_id, pos_item_id, neg_item_ids) where neg_item_ids has length 4.

    Args:
        data_dir: Path to ml-1m directory
        ratings_df: DataFrame with ratings (from splitter)
        num_negatives: Number of negative samples per positive (default: 4)
        implicit_threshold: Minimum rating to consider as positive feedback
    """

    def __init__(self, data_dir: str, ratings_df: pd.DataFrame,
                 num_negatives: int = NEGATIVE_SAMPLE_RATIO,
                 implicit_threshold: int = IMPLICIT_THRESHOLD):
        self.loader = MovieLensDataLoader(data_dir)
        self.movie_id_map = self.loader.get_movie_id_map()
        self.num_negatives = num_negatives
        self.implicit_threshold = implicit_threshold

        # Filter to positive interactions only (implicit feedback)
        self.positives = ratings_df[ratings_df['Rating'] >= implicit_threshold].reset_index(drop=True)

        # Pre-build user->items dict for O(1) negative sampling lookup
        self.user_items: Dict[int, Set[int]] = {}
        for _, row in ratings_df.iterrows():
            user_id = int(row['UserID'])
            movie_id = self.movie_id_map[int(row['MovieID'])]
            if user_id not in self.user_items:
                self.user_items[user_id] = set()
            self.user_items[user_id].add(movie_id)

        self.num_items = self.loader.num_movies

    def __len__(self) -> int:
        return len(self.positives)

    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        row = self.positives.iloc[idx % len(self.positives)]
        user_id = int(row['UserID'])
        pos_movie_id = self.movie_id_map[int(row['MovieID'])]

        # Sample negative items
        user_interacted = self.user_items.get(user_id, set())
        negatives = []
        max_attempts = 100  # Prevent infinite loop
        attempts = 0

        while len(negatives) < self.num_negatives and attempts < max_attempts:
            neg_item = random.randint(0, self.num_items - 1)
            if neg_item not in user_interacted and neg_item not in negatives:
                negatives.append(neg_item)
            attempts += 1

        # If we couldn't find enough negatives (edge case), fill with valid items
        while len(negatives) < self.num_negatives:
            negatives.append(0)  # Item 0 is guaranteed to exist

        return {
            'user': torch.tensor(user_id - 1, dtype=torch.long),  # 0-indexed
            'pos_item': torch.tensor(pos_movie_id, dtype=torch.long),
            'neg_items': torch.tensor(negatives, dtype=torch.long)
        }

    def get_user_items(self, user_id: int) -> Set[int]:
        """Get set of items interacted by user (for evaluation)."""
        return self.user_items.get(user_id + 1, set()).copy()


class LightGCNDataset(Dataset):
    """Dataset for LightGCN with graph structure and negative sampling.

    Returns (user_id, pos_item_id, neg_item_ids) for training.
    Also provides access to the full bipartite graph.

    Args:
        data_dir: Path to ml-1m directory
        ratings_df: DataFrame with ratings (from splitter)
        num_negatives: Number of negative samples per positive
        implicit_threshold: Minimum rating to consider as positive
    """

    def __init__(self, data_dir: str, ratings_df: pd.DataFrame,
                 num_negatives: int = NEGATIVE_SAMPLE_RATIO,
                 implicit_threshold: int = IMPLICIT_THRESHOLD):
        self.data_dir = data_dir
        self.loader = MovieLensDataLoader(data_dir)
        self.movie_id_map = self.loader.get_movie_id_map()
        self.num_negatives = num_negatives
        self.implicit_threshold = implicit_threshold
        self.num_users = self.loader.num_users
        self.num_items = self.loader.num_movies

        # Filter to positive interactions
        self.positives = ratings_df[ratings_df['Rating'] >= implicit_threshold].reset_index(drop=True)

        # Pre-build user->items dict for negative sampling
        self.user_items: Dict[int, Set[int]] = {}
        for _, row in ratings_df.iterrows():
            user_id = int(row['UserID'])
            movie_idx = self.movie_id_map[int(row['MovieID'])]
            if user_id not in self.user_items:
                self.user_items[user_id] = set()
            self.user_items[user_id].add(movie_idx)

        # Build bipartite graph for this split
        from ..graph_builder import build_bipartite_graph
        self._graph = build_bipartite_graph(ratings_df, data_dir, num_users=self.num_users)

    def __len__(self) -> int:
        return len(self.positives)

    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        row = self.positives.iloc[idx % len(self.positives)]
        user_id = int(row['UserID'])
        pos_movie_idx = self.movie_id_map[int(row['MovieID'])]

        # Sample negative items
        user_interacted = self.user_items.get(user_id, set())
        negatives = []
        max_attempts = 100
        attempts = 0

        while len(negatives) < self.num_negatives and attempts < max_attempts:
            neg_item = random.randint(0, self.num_items - 1)
            if neg_item not in user_interacted and neg_item not in negatives:
                negatives.append(neg_item)
            attempts += 1

        while len(negatives) < self.num_negatives:
            negatives.append(0)

        return {
            'user': torch.tensor(user_id - 1, dtype=torch.long),
            'pos_item': torch.tensor(pos_movie_idx, dtype=torch.long),
            'neg_items': torch.tensor(negatives, dtype=torch.long)
        }

    def get_graph(self):
        """Return the bipartite graph for this split."""
        return self._graph

    def get_user_items(self, user_id: int) -> Set[int]:
        """Get set of items interacted by user (for evaluation)."""
        return self.user_items.get(user_id + 1, set()).copy()

    def to_user_node_id(self, user_idx: int) -> int:
        """Convert user index (0-6039) to graph node ID."""
        return user_idx

    def to_item_node_id(self, item_idx: int) -> int:
        """Convert item index (0-num_items-1) to graph node ID."""
        return self.num_users + item_idx

    def from_node_id(self, node_id: int) -> Tuple[str, int]:
        """Convert graph node ID to (type, index)."""
        if node_id < self.num_users:
            return ('user', node_id)
        else:
            return ('item', node_id - self.num_users)
