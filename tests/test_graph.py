import pytest
import torch
from learning.graph_builder import (
    build_bipartite_graph, get_node_type, get_user_node_id,
    get_item_node_id, decompose_node_id
)
from learning.data.data_loader import MovieLensDataLoader
from learning.data.splitter import user_level_split


class TestBipartiteGraph:
    def test_graph_structure(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings.head(5000)
        data = build_bipartite_graph(ratings, data_dir, num_users=6040)

        assert data.num_nodes == 6040 + loader.num_movies
        assert data.edge_index.dim() == 2
        assert data.edge_index.shape[0] == 2
        # Edge count should be 2 * num_ratings (undirected)
        assert data.edge_index.shape[1] == 2 * len(ratings)

    def test_user_node_range(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings.head(5000)
        data = build_bipartite_graph(ratings, data_dir, num_users=6040)

        # Check that all user nodes are in correct range
        for i in range(data.edge_index.shape[1]):
            node = data.edge_index[0, i].item()
            if get_node_type(node, 6040) == 'user':
                assert 0 <= node < 6040

    def test_item_node_range(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings.head(5000)
        data = build_bipartite_graph(ratings, data_dir, num_users=6040)

        num_items = loader.num_movies
        for i in range(data.edge_index.shape[1]):
            node = data.edge_index[0, i].item()
            if get_node_type(node, 6040) == 'item':
                assert 6040 <= node < 6040 + num_items

    def test_edge_attributes(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings.head(5000)
        data = build_bipartite_graph(ratings, data_dir, num_users=6040)

        assert data.edge_attr is not None
        assert len(data.edge_attr) == data.edge_index.shape[1]
        # Ratings should be 1-5
        assert data.edge_attr.min() >= 1
        assert data.edge_attr.max() <= 5

    def test_undirected_edges(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings.head(1000)
        data = build_bipartite_graph(ratings, data_dir, num_users=6040)

        # For each user->item edge, there should be item->user edge
        edge_set = set()
        for i in range(data.edge_index.shape[1]):
            src = data.edge_index[0, i].item()
            dst = data.edge_index[1, i].item()
            edge_set.add((src, dst))

        for i in range(data.edge_index.shape[1]):
            src = data.edge_index[0, i].item()
            dst = data.edge_index[1, i].item()
            assert (dst, src) in edge_set, f"Reverse edge not found for {(src, dst)}"


class TestNodeMapping:
    def test_user_node_id(self):
        assert get_user_node_id(1) == 0
        assert get_user_node_id(6040) == 6039

    def test_item_node_id(self):
        assert get_item_node_id(0, 6040) == 6040
        assert get_item_node_id(100, 6040) == 6140

    def test_node_type(self):
        assert get_node_type(0, 6040) == 'user'
        assert get_node_type(6039, 6040) == 'user'
        assert get_node_type(6040, 6040) == 'item'
        assert get_node_type(9918, 6040) == 'item'

    def test_decompose_node_id(self):
        assert decompose_node_id(0, 6040) == ('user', 0)
        assert decompose_node_id(6039, 6040) == ('user', 6039)
        assert decompose_node_id(6040, 6040) == ('item', 0)
        assert decompose_node_id(6140, 6040) == ('item', 100)
