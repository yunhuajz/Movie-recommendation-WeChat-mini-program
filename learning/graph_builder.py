import torch
import pandas as pd
from typing import Dict, Tuple

from .data.data_loader import MovieLensDataLoader


def build_bipartite_graph(ratings_df: pd.DataFrame,
                          data_dir: str,
                          num_users: int = 6040):
    """Build user-item bipartite graph for LightGCN.

    Node mapping:
        - Users: 0 to num_users-1 (0-6039)
        - Items: num_users to num_users+num_items-1 (6040-9918)

    Creates undirected edges (user->item and item->user) for message passing.

    Args:
        ratings_df: DataFrame with UserID, MovieID, Rating columns
        data_dir: Path to ml-1m directory (for movie_id mapping)
        num_users: Number of users (default 6040)

    Returns:
        PyTorch Geometric Data object with edge_index and edge_attr
    """
    try:
        from torch_geometric.data import Data
    except ImportError:
        # Fallback if PyG not installed
        class Data:
            def __init__(self, edge_index=None, edge_attr=None, num_nodes=None):
                self.edge_index = edge_index
                self.edge_attr = edge_attr
                self.num_nodes = num_nodes

    loader = MovieLensDataLoader(data_dir)
    movie_id_map = loader.get_movie_id_map()
    num_items = loader.num_movies

    edge_list = []
    edge_attrs = []

    for _, row in ratings_df.iterrows():
        user_id = int(row['UserID']) - 1  # Convert to 0-indexed
        movie_id = movie_id_map[int(row['MovieID'])]
        rating = float(row['Rating'])

        # Item node ID with offset
        item_node_id = num_users + movie_id

        # Add undirected edges (user->item and item->user)
        edge_list.append([user_id, item_node_id])
        edge_list.append([item_node_id, user_id])

        # Edge attribute (same rating for both directions)
        edge_attrs.append(rating)
        edge_attrs.append(rating)

    edge_index = torch.tensor(edge_list, dtype=torch.long).t().contiguous()
    edge_attr = torch.tensor(edge_attrs, dtype=torch.float)

    data = Data(
        edge_index=edge_index,
        edge_attr=edge_attr,
        num_nodes=num_users + num_items
    )

    return data


def get_node_type(node_id: int, num_users: int) -> str:
    """Return 'user' or 'item' based on node ID.

    Args:
        node_id: The node ID in the bipartite graph
        num_users: Number of user nodes

    Returns:
        'user' if node_id < num_users, 'item' otherwise
    """
    return 'user' if node_id < num_users else 'item'


def get_user_node_id(user_id: int) -> int:
    """Convert 1-indexed UserID to 0-indexed user node ID.

    Args:
        user_id: UserID from dataset (1-6040)

    Returns:
        User node ID (0-6039)
    """
    return user_id - 1


def get_item_node_id(movie_idx: int, num_users: int) -> int:
    """Convert 0-indexed movie index to item node ID.

    Args:
        movie_idx: 0-indexed movie index
        num_users: Number of user nodes (for offset)

    Returns:
        Item node ID (num_users to num_users+num_items-1)
    """
    return num_users + movie_idx


def decompose_node_id(node_id: int, num_users: int) -> Tuple[str, int]:
    """Decompose node ID into type and original ID.

    Args:
        node_id: Node ID in bipartite graph
        num_users: Number of user nodes

    Returns:
        Tuple of (node_type, original_id) where original_id is
        0-indexed user ID or 0-indexed item index
    """
    if node_id < num_users:
        return ('user', node_id)
    else:
        return ('item', node_id - num_users)
