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
