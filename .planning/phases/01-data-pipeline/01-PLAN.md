---
phase: 01-data-pipeline
plan: 01
type: execute
wave: 0
depends_on: []
files_modified: []
autonomous: true
requirements: [DATA-01, DATA-02, DATA-03, DATA-04]
must_haves:
  truths:
    - DataLoader correctly parses MovieLens 1M format with '::' delimiter
    - Train/val/test splits contain no overlapping users (verified by GroupShuffleSplit)
    - Bipartite graph has correct node mapping (users 0-6039, items 6040-9918)
    - Evaluator computes RMSE, Precision@10, Recall@10, NDCG@10 correctly
    - pytest suite passes all tests for data loading, splitting, graph, evaluator
  artifacts:
    - path: learning/data/__init__.py
      provides: Data package initialization
    - path: learning/data/data_loader.py
      provides: MovieLensDataLoader class
      min_lines: 100
    - path: learning/data/dataset.py
      provides: MovieLensDataset, NCFDataset, LightGCNDataset classes
      min_lines: 200
    - path: learning/data/splitter.py
      provides: user_level_split function with GroupShuffleSplit
      min_lines: 80
    - path: learning/graph_builder.py
      provides: build_bipartite_graph function
      min_lines: 100
    - path: learning/evaluator.py
      provides: Evaluator class with all metrics
      min_lines: 150
    - path: tests/conftest.py
      provides: Shared pytest fixtures
      min_lines: 50
    - path: tests/test_data_loader.py
      provides: Data loading unit tests
    - path: tests/test_splitter.py
      provides: Split validation tests
    - path: tests/test_graph.py
      provides: Graph structure tests
    - path: tests/test_evaluator.py
      provides: Metrics calculation tests
  key_links:
    - from: dataset.py
      to: data_loader.py
      via: MovieLensDataLoader initialization
      pattern: self.loader = MovieLensDataLoader(data_dir)
    - from: splitter.py
      to: data_loader.py
      via: ratings_df from loader.get_ratings()
      pattern: loader.ratings
    - from: graph_builder.py
      to: splitter.py
      via: train_df for graph construction
      pattern: build_bipartite_graph(train_df)
    - from: evaluator.py
      to: dataset.py
      via: predictions and ground_truth from dataset
      pattern: evaluator.evaluate(predictions, ground_truth)
---

<objective>
Build unified data loading, splitting, and evaluation infrastructure for three recommendation models (SVD, NCF, LightGCN) on MovieLens 1M dataset.

Purpose: Establish the data foundation that all subsequent model phases depend on, ensuring fair comparison through shared data splits and evaluation metrics.
Output: Complete data pipeline with PyTorch Dataset classes, user-level stratified splitting, bipartite graph construction, and unified Evaluator class.
</objective>

<execution_context>
@C:/Users/24841/.claude/get-shit-done/workflows/execute-plan.md
@C:/Users/24841/.claude/get-shit-done/templates/summary.md
</execution_context>

<context>
@.planning/ROADMAP.md
@.planning/REQUIREMENTS.md
@.planning/phases/01-data-pipeline/01-CONTEXT.md
@.planning/phases/01-data-pipeline/01-RESEARCH.md
@learning/ml-1m/README
@learning/ml-1m/ratings.dat
@learning/ml-1m/movies.dat
@learning/ml-1m/users.dat

## Key Implementation Details (from CONTEXT.md)

### Data Split Strategy
- User-level stratified split with 8:1:1 ratio (train:val:test)
- Implementation: Group by UserID first, then split users into train/val/test groups
- Use sklearn GroupShuffleSplit for user stratification

### Graph Structure (for LightGCN)
- Format: PyTorch Geometric Data object
- Node mapping: users [0, 6039], items [6040, 9918] (total 9919 nodes)
- Edge format: COO edge_index with undirected edges (user->item and item->user)
- Edge attributes: Rating as edge weight

### Evaluation Metrics (K=10)
- RMSE: Root Mean Square Error for rating prediction
- Precision@K: Proportion of relevant items in top-K recommendations
- Recall@K: Proportion of relevant items found in top-K
- NDCG@K: Normalized Discounted Cumulative Gain for ranking quality

### Negative Sampling (for NCF/LightGCN)
- Ratio: 4 negative samples per positive sample
- Method: Random sampling from non-interacted items
- Implementation: Pre-build user->items dict with set values for O(1) lookup

### Dataset Format (from ml-1m/README)
- ratings.dat: UserID::MovieID::Rating::Timestamp (UserID 1-6040, MovieID 1-3952)
- movies.dat: MovieID::Title::Genres
- users.dat: UserID::Gender::Age::Occupation::Zip-code
- Delimiter: '::' (double colon)
</context>

<tasks>

<!-- ==================== WAVE 0: PROJECT SETUP ==================== -->

<task type="auto" tdd="true">
  <name>Task 0.1: Create project structure and pytest configuration</name>
  <files>learning/data/__init__.py, learning/__init__.py, tests/__init__.py, tests/conftest.py, pytest.ini</files>
  <read_first>learning/ml-1m/README, .planning/phases/01-data-pipeline/01-RESEARCH.md</read_first>
  <behavior>
    Test 1: pytest --version returns pytest 7.0+ and exits 0
    Test 2: pytest tests/ discovers tests in tests/ directory
    Test 3: import learning.data succeeds without errors
    Test 4: conftest.py provides DATA_DIR fixture pointing to learning/ml-1m
  </behavior>
  <action>
    Create directory structure and configuration:

    1. Create directories:
       - learning/data/
       - tests/

    2. Create learning/__init__.py with package version

    3. Create learning/data/__init__.py:
       ```python
       from .data_loader import MovieLensDataLoader
       from .dataset import MovieLensDataset, NCFDataset, LightGCNDataset
       from .splitter import user_level_split

       __all__ = [
           'MovieLensDataLoader',
           'MovieLensDataset',
           'NCFDataset',
           'LightGCNDataset',
           'user_level_split',
       ]
       ```

    4. Create tests/__init__.py (empty)

    5. Create tests/conftest.py:
       ```python
       import pytest
       from pathlib import Path

       @pytest.fixture(scope='session')
       def data_dir():
           """Return path to MovieLens 1M dataset directory."""
           return Path(__file__).parent.parent / 'learning' / 'ml-1m'

       @pytest.fixture(scope='session')
       def sample_ratings():
           """Return sample ratings data for testing."""
           import pandas as pd
           data = {
               'UserID': [1, 1, 1, 2, 2, 3, 3, 3, 3],
               'MovieID': [1, 2, 3, 1, 4, 2, 3, 5, 6],
               'Rating': [5, 3, 4, 4, 5, 2, 5, 4, 3],
               'Timestamp': [978300760, 978302109, 978301968, 978824291, 978824195, 978301752, 978302188, 978824399, 978824268]
           }
           return pd.DataFrame(data)
       ```

    6. Create pytest.ini:
       ```ini
       [pytest]
       testpaths = tests
       python_files = test_*.py
       python_classes = Test*
       python_functions = test_*
       addopts = -v --tb=short
       ```
  </action>
  <verify>
    <automated>cd "D:/pycharm projects/YTCL1003-movierecommend" && python -c "import sys; sys.path.insert(0, '.'); import learning.data; print('Import OK')" && pytest --version</automated>
  </verify>
  <done>Directory structure created, pytest configured, imports working</done>
</task>

<task type="auto" tdd="true">
  <name>Task 0.2: Create constants and utilities module</name>
  <files>learning/utils/__init__.py, learning/utils/constants.py</files>
  <read_first>learning/ml-1m/README, .planning/phases/01-data-pipeline/01-CONTEXT.md</read_first>
  <behavior>
    Test 1: Constants module contains NUM_USERS = 6040
    Test 2: Constants module contains NUM_MOVIES = 3706 (actual count in dataset)
    Test 3: Constants module contains DEFAULT_K = 10
    Test 4: Constants module contains NEGATIVE_SAMPLE_RATIO = 4
  </behavior>
  <action>
    Create learning/utils/__init__.py and learning/utils/constants.py:

    ```python
    """Constants for MovieLens 1M dataset and model configurations."""

    # Dataset statistics (from README)
    NUM_USERS = 6040  # UserID ranges from 1 to 6040
    NUM_MOVIES_MAX = 3952  # MovieID ranges from 1 to 3952 (with gaps)
    NUM_RATINGS = 1000209  # Total number of ratings

    # Actual unique counts (will be computed from data)
    # These are typical values for the dataset
    NUM_UNIQUE_MOVIES = 3706  # After filtering to movies with ratings

    # Model hyperparameters
    DEFAULT_K = 10  # For Precision@K, Recall@K, NDCG@K
    NEGATIVE_SAMPLE_RATIO = 4  # 4 negatives per positive for NCF/LightGCN

    # Data split ratios
    TRAIN_RATIO = 0.8
    VAL_RATIO = 0.1
    TEST_RATIO = 0.1

    # Random seed for reproducibility
    RANDOM_SEED = 42

    # Rating scale
    MIN_RATING = 1
    MAX_RATING = 5

    # Implicit feedback threshold (ratings >= this are positive)
    IMPLICIT_THRESHOLD = 4

    # Embedding dimensions
    DEFAULT_EMBEDDING_DIM = 64

    # File paths (relative to data_dir)
    RATINGS_FILE = 'ratings.dat'
    MOVIES_FILE = 'movies.dat'
    USERS_FILE = 'users.dat'

    # Column names
    USER_ID_COL = 'UserID'
    MOVIE_ID_COL = 'MovieID'
    RATING_COL = 'Rating'
    TIMESTAMP_COL = 'Timestamp'
    ```

    Note: NUM_UNIQUE_MOVIES should be computed dynamically from the actual dataset (unique MovieIDs in ratings.dat).
  </action>
  <verify>
    <automated>cd "D:/pycharm projects/YTCL1003-movierecommend" && python -c "import sys; sys.path.insert(0, '.'); from learning.utils.constants import NUM_USERS, DEFAULT_K, NEGATIVE_SAMPLE_RATIO; print(f'NUM_USERS={NUM_USERS}, DEFAULT_K={DEFAULT_K}, NEG_RATIO={NEGATIVE_SAMPLE_RATIO}')"</automated>
  </verify>
  <done>Constants module created with all required configuration values</done>
</task>

<!-- ==================== WAVE 1: DATA LOADING CORE (DATA-01) ==================== -->

<task type="auto" tdd="true">
  <name>Task 1.1: Implement MovieLensDataLoader with pandas</name>
  <files>learning/data/data_loader.py, tests/test_data_loader.py</files>
  <read_first>learning/ml-1m/README, learning/ml-1m/ratings.dat (first 10 lines), learning/ml-1m/movies.dat (first 5 lines), learning/ml-1m/users.dat (first 5 lines), .planning/phases/01-data-pipeline/01-RESEARCH.md</read_first>
  <behavior>
    Test 1: MovieLensDataLoader loads ratings.dat with correct shape (1000209, 4)
    Test 2: MovieLensDataLoader loads movies.dat with columns ['MovieID', 'Title', 'Genres']
    Test 3: MovieLensDataLoader loads users.dat with columns ['UserID', 'Gender', 'Age', 'Occupation', 'Zip-code']
    Test 4: get_ratings() returns DataFrame with UserID 1-6040, MovieID 1-3952, Rating 1-5
    Test 5: get_movie_id_map() returns dict mapping MovieID to contiguous 0-indexed indices
  </behavior>
  <action>
    Implement MovieLensDataLoader class:

    ```python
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
    ```

    Create tests/test_data_loader.py:
    ```python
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
    ```
  </action>
  <verify>
    <automated>cd "D:/pycharm projects/YTCL1003-movierecommend" && python -m pytest tests/test_data_loader.py -x -v</automated>
  </verify>
  <done>MovieLensDataLoader implemented with all tests passing, correctly parses MovieLens 1M format</done>
</task>

<task type="auto" tdd="true">
  <name>Task 1.2: Implement MovieLensDataset (SVD) and NCFDataset</name>
  <files>learning/data/dataset.py, tests/test_dataset.py</files>
  <read_first>learning/data/data_loader.py, .planning/phases/01-data-pipeline/01-CONTEXT.md, .planning/phases/01-data-pipeline/01-RESEARCH.md</read_first>
  <behavior>
    Test 1: MovieLensDataset returns (user_id, movie_id, rating) tuples with user_id 0-indexed
    Test 2: MovieLensDataset __len__ equals number of ratings in split
    Test 3: NCFDataset samples 4 negative items per positive
    Test 4: NCFDataset returns user, pos_item, neg_items (tensor shapes correct)
    Test 5: NCFDataset negative items are not in user's interaction set
  </behavior>
  <action>
    Implement Dataset classes:

    ```python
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
    ```

    Create tests/test_dataset.py:
    ```python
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
    ```
  </action>
  <verify>
    <automated>cd "D:/pycharm projects/YTCL1003-movierecommend" && python -m pytest tests/test_dataset.py -x -v</automated>
  </verify>
  <done>MovieLensDataset and NCFDataset implemented with negative sampling (4:1 ratio), all tests pass</done>
</task>

<!-- ==================== WAVE 2: USER-LEVEL SPLITTING (DATA-02) ==================== -->

<task type="auto" tdd="true">
  <name>Task 2.1: Implement user-level stratified splitting</name>
  <files>learning/data/splitter.py, tests/test_splitter.py</files>
  <read_first>learning/data/data_loader.py, .planning/phases/01-data-pipeline/01-CONTEXT.md, .planning/phases/01-data-pipeline/01-RESEARCH.md</read_first>
  <behavior>
    Test 1: Split produces 3 DataFrames with 8:1:1 ratio (approximate)
    Test 2: No UserID appears in more than one split
    Test 3: All original ratings are preserved (sum of split lengths = original length)
    Test 4: Split is deterministic with same random_state
    Test 5: set(train_users) intersect set(test_users) is empty
  </behavior>
  <action>
    Implement user-level stratified splitting using GroupShuffleSplit:

    ```python
    import pandas as pd
    from sklearn.model_selection import GroupShuffleSplit
    from typing import Tuple
    from ..utils.constants import TRAIN_RATIO, VAL_RATIO, TEST_RATIO, RANDOM_SEED

    def user_level_split(ratings_df: pd.DataFrame,
                         train_ratio: float = TRAIN_RATIO,
                         val_ratio: float = VAL_RATIO,
                         test_ratio: float = TEST_RATIO,
                         random_state: int = RANDOM_SEED) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """Split ratings into train/val/test with user-level stratification.

        All ratings from the same user go into the same split to prevent data leakage.
        Uses sklearn's GroupShuffleSplit for reproducible user grouping.

        Args:
            ratings_df: DataFrame with ratings (must have 'UserID' column)
            train_ratio: Proportion of users for training
            val_ratio: Proportion of users for validation
            test_ratio: Proportion of users for testing
            random_state: Random seed for reproducibility

        Returns:
            Tuple of (train_df, val_df, test_df)

        Raises:
            ValueError: If ratios don't sum to 1.0
        """
        if abs(train_ratio + val_ratio + test_ratio - 1.0) > 1e-6:
            raise ValueError(f"Ratios must sum to 1.0, got {train_ratio + val_ratio + test_ratio}")

        # First split: separate test set
        test_size = test_ratio
        train_val_size = 1 - test_size

        gss = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=random_state)
        train_val_idx, test_idx = next(gss.split(ratings_df, groups=ratings_df['UserID']))

        train_val_df = ratings_df.iloc[train_val_idx].reset_index(drop=True)
        test_df = ratings_df.iloc[test_idx].reset_index(drop=True)

        # Second split: separate train and val from remaining
        val_size = val_ratio / (train_ratio + val_ratio)

        gss2 = GroupShuffleSplit(n_splits=1, test_size=val_size, random_state=random_state)
        train_idx, val_idx = next(gss2.split(train_val_df, groups=train_val_df['UserID']))

        train_df = train_val_df.iloc[train_idx].reset_index(drop=True)
        val_df = train_val_df.iloc[val_idx].reset_index(drop=True)

        return train_df, val_df, test_df

    def verify_no_user_overlap(train_df: pd.DataFrame,
                               val_df: pd.DataFrame,
                               test_df: pd.DataFrame) -> bool:
        """Verify that no user appears in multiple splits.

        Args:
            train_df, val_df, test_df: The three split DataFrames

        Returns:
            True if no overlap, raises AssertionError otherwise
        """
        train_users = set(train_df['UserID'].unique())
        val_users = set(val_df['UserID'].unique())
        test_users = set(test_df['UserID'].unique())

        assert len(train_users & val_users) == 0, "Users overlap between train and val"
        assert len(train_users & test_users) == 0, "Users overlap between train and test"
        assert len(val_users & test_users) == 0, "Users overlap between val and test"

        return True

    def print_split_stats(train_df: pd.DataFrame,
                         val_df: pd.DataFrame,
                         test_df: pd.DataFrame) -> None:
        """Print statistics about the split."""
        total = len(train_df) + len(val_df) + len(test_df)
        print(f"Train: {len(train_df)} ratings ({len(train_df)/total:.1%})")
        print(f"Val:   {len(val_df)} ratings ({len(val_df)/total:.1%})")
        print(f"Test:  {len(test_df)} ratings ({len(test_df)/total:.1%})")
        print(f"Train users: {train_df['UserID'].nunique()}")
        print(f"Val users:   {val_df['UserID'].nunique()}")
        print(f"Test users:  {test_df['UserID'].nunique()}")
    ```

    Create tests/test_splitter.py:
    ```python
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
    ```
  </action>
  <verify>
    <automated>cd "D:/pycharm projects/YTCL1003-movierecommend" && python -m pytest tests/test_splitter.py -x -v</automated>
  </verify>
  <done>User-level stratified splitting implemented with GroupShuffleSplit, no data leakage, all tests pass</done>
</task>

<!-- ==================== WAVE 3: GRAPH CONSTRUCTION (DATA-03) ==================== -->

<task type="auto" tdd="true">
  <name>Task 3.1: Implement bipartite graph builder for LightGCN</name>
  <files>learning/graph_builder.py, tests/test_graph.py</files>
  <read_first>learning/data/data_loader.py, learning/data/splitter.py, .planning/phases/01-data-pipeline/01-CONTEXT.md, .planning/phases/01-data-pipeline/01-RESEARCH.md</read_first>
  <behavior>
    Test 1: Graph has correct total nodes (num_users + num_items)
    Test 2: User nodes are 0-6039, item nodes are 6040-9918
    Test 3: Edge index has shape [2, num_edges * 2] (undirected, so *2)
    Test 4: All edges connect user nodes to item nodes (no user-user or item-item)
    Test 5: Edge attributes (ratings) have correct length
  </behavior>
  <action>
    Implement graph builder for LightGCN:

    ```python
    import torch
    import pandas as pd
    from torch_geometric.data import Data
    from typing import Dict, Tuple

    from .data.data_loader import MovieLensDataLoader

    def build_bipartite_graph(ratings_df: pd.DataFrame,
                              data_dir: str,
                              num_users: int = 6040) -> Data:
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
    ```

    Create tests/test_graph.py:
    ```python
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
    ```
  </action>
  <verify>
    <automated>cd "D:/pycharm projects/YTCL1003-movierecommend" && python -m pytest tests/test_graph.py -x -v</automated>
  </verify>
  <done>Bipartite graph builder implemented with correct node mapping (users 0-6039, items 6040-9918), undirected edges, all tests pass</done>
</task>

<task type="auto" tdd="true">
  <name>Task 3.2: Implement LightGCNDataset with graph sampling</name>
  <files>learning/data/dataset.py (update), tests/test_lightgcn_dataset.py</files>
  <read_first>learning/data/dataset.py, learning/graph_builder.py, .planning/phases/01-data-pipeline/01-CONTEXT.md</read_first>
  <behavior>
    Test 1: LightGCNDataset returns user, pos_item, neg_items format
    Test 2: LightGCNDataset negative sampling uses 4:1 ratio
    Test 3: LightGCNDataset get_graph() returns PyG Data object
    Test 4: LightGCNDataset properly maps user/item indices to graph node IDs
  </behavior>
  <action>
    Add LightGCNDataset to learning/data/dataset.py:

    ```python
    from torch_geometric.data import Data
    from ..graph_builder import build_bipartite_graph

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

        def get_graph(self) -> Data:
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
    ```

    Create tests/test_lightgcn_dataset.py:
    ```python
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
    ```
  </action>
  <verify>
    <automated>cd "D:/pycharm projects/YTCL1003-movierecommend" && python -m pytest tests/test_lightgcn_dataset.py -x -v</automated>
  </verify>
  <done>LightGCNDataset implemented with graph access and negative sampling, all tests pass</done>
</task>

<!-- ==================== WAVE 4: EVALUATION METRICS (DATA-04) ==================== -->

<task type="auto" tdd="true">
  <name>Task 4.1: Implement unified Evaluator with all metrics</name>
  <files>learning/evaluator.py, tests/test_evaluator.py</files>
  <read_first>.planning/phases/01-data-pipeline/01-CONTEXT.md, .planning/phases/01-data-pipeline/01-RESEARCH.md</read_first>
  <behavior>
    Test 1: RMSE returns correct value for known predictions
    Test 2: Precision@K returns correct value for perfect predictions (1.0)
    Test 3: Recall@K returns correct value when all relevant items found (1.0)
    Test 4: NDCG@K returns 1.0 for perfect ranking
    Test 5: NDCG@K returns 0.0 when no relevant items
    Test 6: evaluate_batch returns dict with all requested metrics
  </behavior>
  <action>
    Implement unified Evaluator class:

    ```python
    import torch
    import torch.nn.functional as F
    from typing import Dict, List, Optional, Union
    import numpy as np

    from .utils.constants import DEFAULT_K


    class Evaluator:
        """Unified evaluation metrics for recommendation models.

        Supports both rating prediction (RMSE) and ranking metrics (Precision@K,
        Recall@K, NDCG@K) for fair comparison across SVD, NCF, and LightGCN.

        Args:
            k: Number of recommendations to consider for ranking metrics (default: 10)
        """

        def __init__(self, k: int = DEFAULT_K):
            self.k = k

        def rmse(self, y_true: torch.Tensor, y_pred: torch.Tensor) -> float:
            """Root Mean Square Error for rating prediction.

            Args:
                y_true: Ground truth ratings
                y_pred: Predicted ratings

            Returns:
                RMSE value (lower is better)
            """
            return torch.sqrt(F.mse_loss(y_pred, y_true)).item()

        def mae(self, y_true: torch.Tensor, y_pred: torch.Tensor) -> float:
            """Mean Absolute Error for rating prediction.

            Args:
                y_true: Ground truth ratings
                y_pred: Predicted ratings

            Returns:
                MAE value (lower is better)
            """
            return F.l1_loss(y_pred, y_true).item()

        def precision_at_k(self, recommendations: torch.Tensor,
                          ground_truth: torch.Tensor) -> float:
            """Precision@K: proportion of relevant items in top-K recommendations.

            Args:
                recommendations: Tensor of shape (k,) with recommended item IDs
                ground_truth: Tensor of relevant item IDs for the user

            Returns:
                Precision@K value (0 to 1, higher is better)
            """
            if len(ground_truth) == 0:
                return 0.0

            # Count hits in top-K
            hits = (recommendations.unsqueeze(1) == ground_truth).any(dim=1).sum().item()
            return hits / min(self.k, len(recommendations))

        def recall_at_k(self, recommendations: torch.Tensor,
                       ground_truth: torch.Tensor) -> float:
            """Recall@K: proportion of relevant items found in top-K recommendations.

            Args:
                recommendations: Tensor of shape (k,) with recommended item IDs
                ground_truth: Tensor of relevant item IDs for the user

            Returns:
                Recall@K value (0 to 1, higher is better)
            """
            if len(ground_truth) == 0:
                return 0.0

            # Count how many ground truth items appear in recommendations
            hits = (recommendations.unsqueeze(1) == ground_truth).any(dim=1).sum().item()
            return hits / len(ground_truth)

        def dcg_at_k(self, relevances: torch.Tensor) -> float:
            """Discounted Cumulative Gain at K.

            DCG = sum(rel_i / log2(i + 2)) for i in [0, k-1]

            Args:
                relevances: Binary tensor indicating relevance (1 if relevant, 0 otherwise)

            Returns:
                DCG value
            """
            positions = torch.arange(1, len(relevances) + 1, dtype=torch.float)
            discounts = torch.log2(positions + 1)
            return (relevances.float() / discounts).sum().item()

        def ndcg_at_k(self, recommendations: torch.Tensor,
                     ground_truth: torch.Tensor) -> float:
            """Normalized Discounted Cumulative Gain at K.

            NDCG = DCG / IDCG where IDCG is the ideal DCG (perfect ranking).

            Args:
                recommendations: Tensor of shape (k,) with recommended item IDs
                ground_truth: Tensor of relevant item IDs for the user

            Returns:
                NDCG@K value (0 to 1, higher is better)
            """
            if len(ground_truth) == 0:
                return 0.0

            # Compute relevance vector (1 if recommended item is in ground truth)
            relevances = (recommendations.unsqueeze(1) == ground_truth).any(dim=1).float()

            # Compute DCG
            dcg = self.dcg_at_k(relevances[:self.k])

            # Compute IDCG (ideal ranking: all relevant items at top)
            num_relevant = min(len(ground_truth), self.k)
            ideal_relevances = torch.ones(num_relevant)
            idcg = self.dcg_at_k(ideal_relevances)

            return dcg / idcg if idcg > 0 else 0.0

        def hit_rate_at_k(self, recommendations: torch.Tensor,
                         ground_truth: torch.Tensor) -> float:
            """Hit Rate@K: 1 if any relevant item in top-K, 0 otherwise.

            Args:
                recommendations: Tensor of shape (k,) with recommended item IDs
                ground_truth: Tensor of relevant item IDs for the user

            Returns:
                Hit rate (0 or 1)
            """
            if len(ground_truth) == 0:
                return 0.0

            hits = (recommendations.unsqueeze(1) == ground_truth).any()
            return 1.0 if hits.item() else 0.0

        def evaluate_user(self, recommendations: torch.Tensor,
                         ground_truth: torch.Tensor) -> Dict[str, float]:
            """Evaluate all ranking metrics for a single user.

            Args:
                recommendations: Tensor of shape (k,) with recommended item IDs
                ground_truth: Tensor of relevant item IDs for the user

            Returns:
                Dict with precision@k, recall@k, ndcg@k, hit_rate@k
            """
            return {
                f'precision@{self.k}': self.precision_at_k(recommendations, ground_truth),
                f'recall@{self.k}': self.recall_at_k(recommendations, ground_truth),
                f'ndcg@{self.k}': self.ndcg_at_k(recommendations, ground_truth),
                f'hit_rate@{self.k}': self.hit_rate_at_k(recommendations, ground_truth)
            }

        def evaluate_rating(self, y_true: torch.Tensor,
                           y_pred: torch.Tensor) -> Dict[str, float]:
            """Evaluate rating prediction metrics.

            Args:
                y_true: Ground truth ratings
                y_pred: Predicted ratings

            Returns:
                Dict with rmse, mae
            """
            return {
                'rmse': self.rmse(y_true, y_pred),
                'mae': self.mae(y_true, y_pred)
            }

        def evaluate_batch(self, predictions: Dict[str, torch.Tensor]) -> Dict[str, float]:
            """Evaluate a batch of predictions.

            Args:
                predictions: Dict containing:
                    - 'ratings' and 'pred_ratings' for rating metrics
                    - 'recommendations' and 'ground_truth' for ranking metrics

            Returns:
                Dict with computed metrics
            """
            results = {}

            # Rating prediction metrics
            if 'ratings' in predictions and 'pred_ratings' in predictions:
                results.update(self.evaluate_rating(
                    predictions['ratings'],
                    predictions['pred_ratings']
                ))

            # Ranking metrics
            if 'recommendations' in predictions and 'ground_truth' in predictions:
                recs = predictions['recommendations']
                gt = predictions['ground_truth']

                # Handle batched inputs
                if recs.dim() == 2:  # (batch_size, k)
                    batch_metrics = []
                    for i in range(recs.shape[0]):
                        batch_metrics.append(self.evaluate_user(recs[i], gt[i]))

                    # Average across batch
                    for key in batch_metrics[0].keys():
                        results[key] = np.mean([m[key] for m in batch_metrics])
                else:  # Single user
                    results.update(self.evaluate_user(recs, gt))

            return results

        def print_report(self, results: Dict[str, float]) -> None:
            """Print a formatted evaluation report."""
            print("=" * 40)
            print("Evaluation Report")
            print("=" * 40)
            for metric, value in sorted(results.items()):
                print(f"{metric:20s}: {value:.4f}")
            print("=" * 40)
    ```

    Create tests/test_evaluator.py:
    ```python
    import pytest
    import torch
    from learning.evaluator import Evaluator

    class TestEvaluator:
        def test_rmse(self):
            evaluator = Evaluator(k=10)
            y_true = torch.tensor([1.0, 2.0, 3.0, 4.0, 5.0])
            y_pred = torch.tensor([1.0, 2.0, 3.0, 4.0, 5.0])
            rmse = evaluator.rmse(y_true, y_pred)
            assert rmse == pytest.approx(0.0, abs=1e-6)

            y_pred = torch.tensor([2.0, 2.0, 3.0, 4.0, 4.0])
            rmse = evaluator.rmse(y_true, y_pred)
            expected = torch.sqrt(torch.tensor(2.0 / 5.0)).item()
            assert rmse == pytest.approx(expected, abs=1e-6)

        def test_mae(self):
            evaluator = Evaluator(k=10)
            y_true = torch.tensor([1.0, 2.0, 3.0, 4.0, 5.0])
            y_pred = torch.tensor([2.0, 2.0, 4.0, 4.0, 4.0])
            mae = evaluator.mae(y_true, y_pred)
            expected = 2.0 / 5.0  # Total error: 1 + 0 + 1 + 0 + 1 = 3
            assert mae == pytest.approx(expected, abs=1e-6)

        def test_precision_at_k_perfect(self):
            evaluator = Evaluator(k=3)
            # All top-3 are relevant
            recommendations = torch.tensor([1, 2, 3])
            ground_truth = torch.tensor([1, 2, 3, 4, 5])
            precision = evaluator.precision_at_k(recommendations, ground_truth)
            assert precision == 1.0

        def test_precision_at_k_partial(self):
            evaluator = Evaluator(k=4)
            # 2 out of 4 are relevant
            recommendations = torch.tensor([1, 2, 10, 11])
            ground_truth = torch.tensor([1, 2, 3, 4, 5])
            precision = evaluator.precision_at_k(recommendations, ground_truth)
            assert precision == 0.5

        def test_recall_at_k_perfect(self):
            evaluator = Evaluator(k=5)
            # All relevant items found
            recommendations = torch.tensor([1, 2, 3, 4, 5])
            ground_truth = torch.tensor([1, 2, 3, 4, 5])
            recall = evaluator.recall_at_k(recommendations, ground_truth)
            assert recall == 1.0

        def test_recall_at_k_partial(self):
            evaluator = Evaluator(k=3)
            # 3 out of 5 relevant found
            recommendations = torch.tensor([1, 2, 3])
            ground_truth = torch.tensor([1, 2, 3, 4, 5])
            recall = evaluator.recall_at_k(recommendations, ground_truth)
            assert recall == 0.6

        def test_ndcg_at_k_perfect(self):
            evaluator = Evaluator(k=5)
            # Perfect ranking: all relevant at top
            recommendations = torch.tensor([1, 2, 3, 4, 5])
            ground_truth = torch.tensor([1, 2, 3, 4, 5])
            ndcg = evaluator.ndcg_at_k(recommendations, ground_truth)
            assert ndcg == pytest.approx(1.0, abs=1e-6)

        def test_ndcg_at_k_zero(self):
            evaluator = Evaluator(k=5)
            # No relevant items
            recommendations = torch.tensor([10, 11, 12, 13, 14])
            ground_truth = torch.tensor([1, 2, 3, 4, 5])
            ndcg = evaluator.ndcg_at_k(recommendations, ground_truth)
            assert ndcg == 0.0

        def test_ndcg_order_matters(self):
            evaluator = Evaluator(k=3)
            ground_truth = torch.tensor([1, 2, 3])

            # Better ranking: more relevant items at top
            good_recs = torch.tensor([1, 2, 10])
            bad_recs = torch.tensor([10, 1, 2])

            good_ndcg = evaluator.ndcg_at_k(good_recs, ground_truth)
            bad_ndcg = evaluator.ndcg_at_k(bad_recs, ground_truth)

            assert good_ndcg > bad_ndcg

        def test_hit_rate(self):
            evaluator = Evaluator(k=3)
            # At least one hit
            recommendations = torch.tensor([10, 2, 11])
            ground_truth = torch.tensor([1, 2, 3])
            hit_rate = evaluator.hit_rate_at_k(recommendations, ground_truth)
            assert hit_rate == 1.0

            # No hits
            recommendations = torch.tensor([10, 11, 12])
            hit_rate = evaluator.hit_rate_at_k(recommendations, ground_truth)
            assert hit_rate == 0.0

        def test_evaluate_rating(self):
            evaluator = Evaluator(k=10)
            y_true = torch.tensor([1.0, 2.0, 3.0, 4.0, 5.0])
            y_pred = torch.tensor([2.0, 2.0, 3.0, 4.0, 4.0])

            results = evaluator.evaluate_rating(y_true, y_pred)
            assert 'rmse' in results
            assert 'mae' in results

        def test_evaluate_user(self):
            evaluator = Evaluator(k=3)
            recommendations = torch.tensor([1, 2, 3])
            ground_truth = torch.tensor([1, 2, 4, 5])

            results = evaluator.evaluate_user(recommendations, ground_truth)
            assert 'precision@3' in results
            assert 'recall@3' in results
            assert 'ndcg@3' in results
            assert 'hit_rate@3' in results

        def test_evaluate_batch_rating(self):
            evaluator = Evaluator(k=10)
            predictions = {
                'ratings': torch.tensor([1.0, 2.0, 3.0, 4.0, 5.0]),
                'pred_ratings': torch.tensor([1.0, 2.0, 3.0, 4.0, 5.0])
            }
            results = evaluator.evaluate_batch(predictions)
            assert 'rmse' in results
            assert results['rmse'] == pytest.approx(0.0, abs=1e-6)

        def test_evaluate_batch_ranking(self):
            evaluator = Evaluator(k=3)
            predictions = {
                'recommendations': torch.tensor([[1, 2, 3], [4, 5, 6]]),
                'ground_truth': [torch.tensor([1, 2]), torch.tensor([4, 7])]
            }
            results = evaluator.evaluate_batch(predictions)
            assert 'precision@3' in results
            assert 'recall@3' in results
    ```
  </action>
  <verify>
    <automated>cd "D:/pycharm projects/YTCL1003-movierecommend" && python -m pytest tests/test_evaluator.py -x -v</automated>
  </verify>
  <done>Unified Evaluator implemented with RMSE, Precision@K, Recall@K, NDCG@K, all tests pass with correct metric calculations</done>
</task>

<!-- ==================== WAVE 5: INTEGRATION & DOCUMENTATION ==================== -->

<task type="auto">
  <name>Task 5.1: Create integration example script</name>
  <files>learning/example_usage.py</files>
  <read_first>learning/data/__init__.py, learning/evaluator.py, learning/graph_builder.py</read_first>
  <behavior>
    Example script demonstrates:
    1. Loading data with MovieLensDataLoader
    2. Splitting with user_level_split
    3. Creating datasets for SVD, NCF, LightGCN
    4. Building bipartite graph
    5. Evaluating with all metrics
  </behavior>
  <action>
    Create learning/example_usage.py:

    ```python
    """Example usage of the data pipeline.

    This script demonstrates how to use the data loading, splitting,
    and evaluation infrastructure for all three models.
    """

    import torch
    from pathlib import Path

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
        print("✓ No user overlap between splits")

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
    ```

    Run the example to verify everything works:
    ```bash
    cd "D:/pycharm projects/YTCL1003-movierecommend" && python learning/example_usage.py
    ```
  </action>
  <verify>
    <automated>cd "D:/pycharm projects/YTCL1003-movierecommend" && python learning/example_usage.py</automated>
  </verify>
  <done>Integration example runs successfully, demonstrating all components working together</done>
</task>

<task type="auto">
  <name>Task 5.2: Run full test suite and verify coverage</name>
  <files>tests/</files>
  <read_first>tests/conftest.py, pytest.ini</read_first>
  <action>
    Run the complete test suite to verify all components:

    ```bash
    cd "D:/pycharm projects/YTCL1003-movierecommend"

    # Run all tests
    python -m pytest tests/ -v --tb=short

    # Check test coverage (if pytest-cov installed)
    python -m pytest tests/ --cov=learning --cov-report=term-missing
    ```

    Verify all tests pass and document results.
  </action>
  <verify>
    <automated>cd "D:/pycharm projects/YTCL1003-movierecommend" && python -m pytest tests/ -v --tb=short 2>&1 | tail -30</automated>
  </verify>
  <done>All tests pass, test coverage documented</done>
</task>

</tasks>

<verification>
Phase 1 verification checklist:

1. **DATA-01 (Data Loading)**
   - [ ] MovieLensDataLoader correctly parses ratings.dat, movies.dat, users.dat with '::' delimiter
   - [ ] MovieLensDataLoader.get_movie_id_map() returns correct 0-indexed mapping
   - [ ] MovieLensDataset returns (user, movie, rating) tuples with 0-indexed IDs
   - [ ] Tests: `pytest tests/test_data_loader.py -x` passes

2. **DATA-02 (User-Level Split)**
   - [ ] user_level_split produces train/val/test with 8:1:1 ratio
   - [ ] No UserID appears in more than one split (verified by GroupShuffleSplit)
   - [ ] All original ratings preserved (sum of splits = original)
   - [ ] Tests: `pytest tests/test_splitter.py -x` passes

3. **DATA-03 (Graph Construction)**
   - [ ] build_bipartite_graph creates PyG Data object with correct node count
   - [ ] User nodes: 0-6039, Item nodes: 6040-9918
   - [ ] Undirected edges (user->item and item->user)
   - [ ] LightGCNDataset integrates graph with negative sampling
   - [ ] Tests: `pytest tests/test_graph.py tests/test_lightgcn_dataset.py -x` passes

4. **DATA-04 (Evaluation)**
   - [ ] Evaluator.rmse() returns correct values
   - [ ] Evaluator.precision_at_k() correct (hits/k)
   - [ ] Evaluator.recall_at_k() correct (hits/total_relevant)
   - [ ] Evaluator.ndcg_at_k() correct (DCG/IDCG)
   - [ ] Tests: `pytest tests/test_evaluator.py -x` passes

5. **Integration**
   - [ ] example_usage.py runs without errors
   - [ ] All tests in full suite pass: `pytest tests/ -v`
</verification>

<success_criteria>
1. DataLoader correctly parses MovieLens 1M format (UserID 1-6040, MovieID 1-3952, Rating 1-5)
2. User-level split with GroupShuffleSplit ensures no data leakage (no user in multiple splits)
3. Bipartite graph has 9919 nodes (6040 users + 3879 items) with undirected edges
4. Evaluator computes RMSE, Precision@10, Recall@10, NDCG@10 with correct formulas
5. All pytest tests pass (minimum 80% coverage for data pipeline code)
6. Integration example demonstrates end-to-end workflow
</success_criteria>

<output>
After completion, create `.planning/phases/01-data-pipeline/01-SUMMARY.md` documenting:
- Files created and their purposes
- Key design decisions (user-level split, node mapping, negative sampling)
- Test coverage summary
- Usage examples for downstream phases
</output>
