import pytest
import pandas as pd
from learning.data.data_loader import MovieLensDataLoader


class TestMovieLensDataLoader:
    def test_load_ratings_shape(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings
        assert isinstance(ratings, pd.DataFrame)
        assert ratings.shape == (1000209, 4)
        assert list(ratings.columns) == ['UserID', 'MovieID', 'Rating', 'Timestamp']

    def test_load_movies_shape(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        movies = loader.movies
        assert isinstance(movies, pd.DataFrame)
        assert list(movies.columns) == ['MovieID', 'Title', 'Genres']

    def test_load_users_shape(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        users = loader.users
        assert isinstance(users, pd.DataFrame)
        assert list(users.columns) == ['UserID', 'Gender', 'Age', 'Occupation', 'Zip-code']

    def test_rating_ranges(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings = loader.ratings
        assert ratings['UserID'].min() == 1
        assert ratings['UserID'].max() == 6040
        assert ratings['Rating'].min() == 1
        assert ratings['Rating'].max() == 5

    def test_movie_id_map(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        movie_map = loader.get_movie_id_map()
        assert isinstance(movie_map, dict)
        assert len(movie_map) == loader.num_movies
        # Check mapping is 0-indexed contiguous
        assert set(movie_map.values()) == set(range(loader.num_movies))

    def test_immutability(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        ratings1 = loader.ratings
        ratings1['NewCol'] = 1
        ratings2 = loader.ratings
        assert 'NewCol' not in ratings2.columns

    def test_num_users(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        assert loader.num_users == 6040

    def test_num_movies(self, data_dir):
        loader = MovieLensDataLoader(data_dir)
        assert loader.num_movies == 3706  # Expected unique movies with ratings
