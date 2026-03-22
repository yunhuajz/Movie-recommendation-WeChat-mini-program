import pytest
import torch
from learning.data.dataset import LightGCNDataset
from learning.data.data_loader import MovieLensDataLoader


class TestLightGCNDataset:
    def test_dataset_length(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings.head(5000)
        dataset = LightGCNDataset(data_dir, ratings, num_negatives=4)

        # Length should equal number of positive interactions
        positives = ratings[ratings['Rating'] >= 4]
        assert len(dataset) == len(positives)

    def test_sample_format(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings.head(5000)
        dataset = LightGCNDataset(data_dir, ratings, num_negatives=4)

        sample = dataset[0]
        assert 'user' in sample
        assert 'pos_item' in sample
        assert 'neg_items' in sample
        assert sample['neg_items'].shape[0] == 4

    def test_get_graph(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings.head(5000)
        dataset = LightGCNDataset(data_dir, ratings)

        graph = dataset.get_graph()
        assert graph.num_nodes == 6040 + loader.num_movies
        assert graph.edge_index.shape[0] == 2

    def test_node_id_conversions(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings.head(1000)
        dataset = LightGCNDataset(data_dir, ratings)

        # User node ID conversion
        assert dataset.to_user_node_id(0) == 0
        assert dataset.to_user_node_id(6039) == 6039

        # Item node ID conversion (with offset)
        assert dataset.to_item_node_id(0) == 6040
        assert dataset.to_item_node_id(100) == 6140

        # Reverse conversion
        assert dataset.from_node_id(0) == ('user', 0)
        assert dataset.from_node_id(6039) == ('user', 6039)
        assert dataset.from_node_id(6040) == ('item', 0)
        assert dataset.from_node_id(6140) == ('item', 100)

    def test_negative_sampling(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings.head(10000)
        dataset = LightGCNDataset(data_dir, ratings, num_negatives=4)

        for i in range(min(50, len(dataset))):
            sample = dataset[i]
            user_idx = sample['user'].item()
            pos_item = sample['pos_item'].item()
            neg_items = sample['neg_items'].tolist()

            user_interacted = dataset.get_user_items(user_idx)
            assert pos_item in user_interacted
            for neg in neg_items:
                assert neg not in user_interacted, f"Negative {neg} in user {user_idx} history"
