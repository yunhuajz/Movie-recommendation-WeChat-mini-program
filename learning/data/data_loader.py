import pandas as pd
from pathlib import Path
from typing import Dict, Tuple, Optional


class MovieLensDataLoader:
    """Unified data loader for MovieLens 1M dataset.

    Loads ratings, movies, and users data from raw .dat files.
    Provides mappings between MovieID and contiguous indices for embedding layers.

    Args:
        data_dir: Path to directory containing ml-1m data files
    """

    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self._ratings: Optional[pd.DataFrame] = None
        self._movies: Optional[pd.DataFrame] = None
        self._users: Optional[pd.DataFrame] = None
        self._movie_id_map: Optional[Dict[int, int]] = None
        self._id_to_movie_map: Optional[Dict[int, int]] = None
        self._load_data()

    def _load_data(self) -> None:
        """Load all data files with '::' delimiter."""
        # Load ratings: UserID::MovieID::Rating::Timestamp
        self._ratings = pd.read_table(
            self.data_dir / 'ratings.dat',
            sep='::',
            header=None,
            engine='python',
            names=['UserID', 'MovieID', 'Rating', 'Timestamp'],
            dtype={'UserID': int, 'MovieID': int, 'Rating': int, 'Timestamp': int}
        )

        # Load movies: MovieID::Title::Genres
        self._movies = pd.read_table(
            self.data_dir / 'movies.dat',
            sep='::',
            header=None,
            engine='python',
            names=['MovieID', 'Title', 'Genres'],
            encoding='latin-1'  # Some titles have special characters
        )

        # Load users: UserID::Gender::Age::Occupation::Zip-code
        self._users = pd.read_table(
            self.data_dir / 'users.dat',
            sep='::',
            header=None,
            engine='python',
            names=['UserID', 'Gender', 'Age', 'Occupation', 'Zip-code']
        )

        # Create movie ID mapping (MovieID -> 0-indexed contiguous)
        unique_movies = sorted(self._ratings['MovieID'].unique())
        self._movie_id_map = {mid: idx for idx, mid in enumerate(unique_movies)}
        self._id_to_movie_map = {idx: mid for mid, idx in self._movie_id_map.items()}

    @property
    def ratings(self) -> pd.DataFrame:
        """Return ratings DataFrame."""
        return self._ratings.copy()  # Return copy to prevent mutation

    @property
    def movies(self) -> pd.DataFrame:
        """Return movies DataFrame."""
        return self._movies.copy()

    @property
    def users(self) -> pd.DataFrame:
        """Return users DataFrame."""
        return self._users.copy()

    @property
    def num_users(self) -> int:
        """Return number of unique users."""
        return self._ratings['UserID'].nunique()

    @property
    def num_movies(self) -> int:
        """Return number of unique movies (with ratings)."""
        return len(self._movie_id_map)

    @property
    def num_ratings(self) -> int:
        """Return total number of ratings."""
        return len(self._ratings)

    def get_movie_id_map(self) -> Dict[int, int]:
        """Return mapping from original MovieID to 0-indexed contiguous index.

        Returns:
            Dict mapping MovieID -> index (0 to num_movies-1)
        """
        return self._movie_id_map.copy()

    def get_index_to_movie_map(self) -> Dict[int, int]:
        """Return reverse mapping from index to original MovieID.

        Returns:
            Dict mapping index -> MovieID
        """
        return self._id_to_movie_map.copy()

    def get_movie_title(self, movie_id: int) -> str:
        """Get movie title by MovieID."""
        movie = self._movies[self._movies['MovieID'] == movie_id]
        if movie.empty:
            return f"Unknown Movie ({movie_id})"
        return movie['Title'].values[0]
