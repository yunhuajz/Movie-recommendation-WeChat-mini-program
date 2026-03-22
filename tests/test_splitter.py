import pytest
import pandas as pd
from learning.data.splitter import user_level_split, verify_no_user_overlap
from learning.data.data_loader import MovieLensDataLoader


class TestUserLevelSplit:
    def test_split_ratios(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings
        train_df, val_df, test_df = user_level_split(ratings, 0.8, 0.1, 0.1)

        total = len(train_df) + len(val_df) + len(test_df)
        assert len(train_df) / total == pytest.approx(0.8, abs=0.05)
        assert len(val_df) / total == pytest.approx(0.1, abs=0.05)
        assert len(test_df) / total == pytest.approx(0.1, abs=0.05)

    def test_no_user_overlap(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings
        train_df, val_df, test_df = user_level_split(ratings)

        # verify_no_user_overlap raises if there's overlap
        assert verify_no_user_overlap(train_df, val_df, test_df) is True

    def test_all_data_preserved(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings
        train_df, val_df, test_df = user_level_split(ratings)

        total_split = len(train_df) + len(val_df) + len(test_df)
        assert total_split == len(ratings)

    def test_reproducibility(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings

        train1, val1, test1 = user_level_split(ratings, random_state=42)
        train2, val2, test2 = user_level_split(ratings, random_state=42)

        assert train1['UserID'].tolist() == train2['UserID'].tolist()
        assert val1['UserID'].tolist() == val2['UserID'].tolist()
        assert test1['UserID'].tolist() == test2['UserID'].tolist()

    def test_user_counts(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings
        train_df, val_df, test_df = user_level_split(ratings)

        total_users = ratings['UserID'].nunique()
        split_users = train_df['UserID'].nunique() + val_df['UserID'].nunique() + test_df['UserID'].nunique()
        assert split_users == total_users

    def test_invalid_ratios(self):
        df = pd.DataFrame({'UserID': [1, 2, 3], 'Rating': [4, 5, 3]})
        with pytest.raises(ValueError):
            user_level_split(df, 0.5, 0.5, 0.5)  # Sums to 1.5
