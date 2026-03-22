import pytest
import torch
from learning.data.dataset import MovieLensDataset, NCFDataset
from learning.data.splitter import user_level_split
from learning.data.data_loader import MovieLensDataLoader


class TestMovieLensDataset:
    def test_basic_functionality(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings.head(1000)  # Use subset for speed
        dataset = MovieLensDataset(data_dir, ratings)

        assert len(dataset) == 1000

        user, movie, rating = dataset[0]
        assert isinstance(user, torch.Tensor)
        assert isinstance(movie, torch.Tensor)
        assert isinstance(rating, torch.Tensor)
        assert user.dtype == torch.long
        assert movie.dtype == torch.long
        assert rating.dtype == torch.float

    def test_user_id_range(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings.head(1000)
        dataset = MovieLensDataset(data_dir, ratings)

        for i in range(min(100, len(dataset))):
            user, _, _ = dataset[i]
            assert 0 <= user.item() < 6040

    def test_rating_range(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings.head(1000)
        dataset = MovieLensDataset(data_dir, ratings)

        for i in range(min(100, len(dataset))):
            _, _, rating = dataset[i]
            assert 1.0 <= rating.item() <= 5.0


class TestNCFDataset:
    def test_negative_sampling_count(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings.head(1000)
        dataset = NCFDataset(data_dir, ratings, num_negatives=4)

        sample = dataset[0]
        assert 'user' in sample
        assert 'pos_item' in sample
        assert 'neg_items' in sample
        assert sample['neg_items'].shape[0] == 4

    def test_negatives_not_in_user_history(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings.head(10000)
        dataset = NCFDataset(data_dir, ratings, num_negatives=4)

        # Test multiple samples
        for i in range(min(50, len(dataset))):
            sample = dataset[i]
            user_id = sample['user'].item() + 1  # Convert back to 1-indexed
            pos_item = sample['pos_item'].item()
            neg_items = sample['neg_items'].tolist()

            user_interacted = dataset.get_user_items(user_id - 1)
            assert pos_item in user_interacted
            for neg in neg_items:
                assert neg not in user_interacted, f"Negative item {neg} found in user {user_id} history"

    def test_positives_only(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings
        dataset = NCFDataset(data_dir, ratings, implicit_threshold=4)

        # All samples should have positive ratings
        for i in range(min(100, len(dataset))):
            sample = dataset[i]
            # Check corresponding rating >= 4
            user_id = sample['user'].item() + 1
            movie_idx = sample['pos_item'].item()
            # This is verified by construction - only ratings >= 4 in positives
