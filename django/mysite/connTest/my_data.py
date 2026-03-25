import pandas as pd
import numpy as np
import pickle
import random
import os

# Global cache for pickle data - loaded once per process
_data_cache = None
_movie_matrics_cache = None
_users_matrics_cache = None


def _validate_path(base_path: str, filename: str) -> str:
    """Validate and normalize file path to prevent traversal attacks.

    Args:
        base_path: The base directory path
        filename: The filename to join with base_path

    Returns:
        Absolute path to the file

    Raises:
        ValueError: If path traversal is detected
    """
    full_path = os.path.abspath(os.path.join(base_path, filename))
    base_abs = os.path.abspath(base_path)
    if not full_path.startswith(base_abs):
        raise ValueError(f"Invalid path: attempted directory traversal for {filename}")
    return full_path


def _get_cached_data(PROJECT_ROOT):
    """Load and cache preprocess.p data - loaded only once."""
    global _data_cache
    if _data_cache is None:
        data_path = _validate_path(PROJECT_ROOT, 'preprocess.p')
        if not os.path.exists(data_path):
            raise FileNotFoundError(f"Data file not found: {data_path}")
        with open(data_path, 'rb') as f:
            _data_cache = pickle.load(f)
    return _data_cache


def _get_cached_movie_matrics(PROJECT_ROOT):
    """Load and cache movie_matrics.p - loaded only once."""
    global _movie_matrics_cache
    if _movie_matrics_cache is None:
        matrics_path = _validate_path(PROJECT_ROOT, 'movie_matrics.p')
        if not os.path.exists(matrics_path):
            raise FileNotFoundError(f"Data file not found: {matrics_path}")
        with open(matrics_path, 'rb') as f:
            _movie_matrics_cache = pickle.load(f)
    return _movie_matrics_cache


def _get_cached_users_matrics(PROJECT_ROOT):
    """Load and cache users_matrics.p - loaded only once."""
    global _users_matrics_cache
    if _users_matrics_cache is None:
        matrics_path = _validate_path(PROJECT_ROOT, 'users_matrics.p')
        if not os.path.exists(matrics_path):
            raise FileNotFoundError(f"Data file not found: {matrics_path}")
        with open(matrics_path, 'rb') as f:
            _users_matrics_cache = pickle.load(f)
    return _users_matrics_cache

def _get_movieid2idx(movies):
    """Build movie ID to index mapping."""
    return {val[0]: i for i, val in enumerate(movies.values)}

def get_random_movies(PROJECT_ROOT):
    """Get 5 random movies from the dataset."""
    data = _get_cached_data(PROJECT_ROOT)
    movies_orig = data[10]  # movies_orig is at index 10

    # Total number of movies in dataset
    num_movies = len(movies_orig)
    random_movies = [random.randint(0, num_movies - 1) for _ in range(5)]
    return movies_orig[random_movies]

def get_a_movie(PROJECT_ROOT, movie_id):
    """Get a specific movie by ID."""
    data = _get_cached_data(PROJECT_ROOT)
    movies = data[7]
    movies_orig = data[10]

    # Movie ID to index mapping (dataset ID != index)
    movieid2idx = _get_movieid2idx(movies)
    idx = movieid2idx.get(movie_id)
    if idx is None:
        return None
    return movies_orig[idx]

def recommend_same_type_movie(PROJECT_ROOT, movie_id_val, top_k=20):
    """Recommend movies of the same type using content-based similarity."""
    data = _get_cached_data(PROJECT_ROOT)
    movies = data[7]
    movies_orig = data[10]

    movieid2idx = _get_movieid2idx(movies)
    idx = movieid2idx.get(movie_id_val)
    if idx is None:
        return []

    movie_matrics = _get_cached_movie_matrics(PROJECT_ROOT)

    # Normalize movie feature matrix
    num_movies = movie_matrics.shape[0]
    norm_movie_matrics = np.sqrt(np.sum(np.square(movie_matrics), axis=1)).reshape(num_movies, 1)
    normalized_movie_matrics = movie_matrics / norm_movie_matrics

    # Get selected movie feature vector
    feature_dim = movie_matrics.shape[1]
    probs_embeddings = movie_matrics[idx].reshape([1, feature_dim])
    probs_embeddings = probs_embeddings / np.sqrt(np.sum(np.square(probs_embeddings)))

    # Calculate similarity
    probs_similarity = np.matmul(probs_embeddings, np.transpose(normalized_movie_matrics))
    p = np.squeeze(probs_similarity)
    p[np.argsort(p)[:-top_k]] = 0
    p = p / np.sum(p)

    results = set()
    target_count = min(5, num_movies)
    while len(results) < target_count:
        c = np.random.choice(num_movies, 1, p=p)[0]
        results.add(c)
    final_results = [movies_orig[val] for val in results]
    return final_results

def recommend_other_favorite_movie(PROJECT_ROOT, movie_id_val, top_k=20):
    """Recommend movies based on collaborative filtering (users who liked this also liked)."""
    data = _get_cached_data(PROJECT_ROOT)
    movies = data[7]
    movies_orig = data[10]

    movieid2idx = _get_movieid2idx(movies)
    idx = movieid2idx.get(movie_id_val)
    if idx is None:
        return []

    movie_matrics = _get_cached_movie_matrics(PROJECT_ROOT)
    users_matrics = _get_cached_users_matrics(PROJECT_ROOT)

    # Find similar users who like this movie
    feature_dim = movie_matrics.shape[1]
    num_movies = movie_matrics.shape[0]
    num_users = users_matrics.shape[0]

    probs_movie_embeddings = movie_matrics[idx].reshape([1, feature_dim])
    probs_movie_embeddings = probs_movie_embeddings / np.sqrt(np.sum(np.square(probs_movie_embeddings)))

    norm_users_matrics = np.sqrt(np.sum(np.square(users_matrics), axis=1)).reshape(num_users, 1)
    normalized_users_matrics = users_matrics / norm_users_matrics
    probs_user_favorite_similarity = np.matmul(probs_movie_embeddings, np.transpose(normalized_users_matrics))

    favorite_user_id = np.argsort(probs_user_favorite_similarity)[0][-top_k:]

    # Filter out invalid user IDs (ID 0 would cause -1 index)
    favorite_user_id = favorite_user_id[favorite_user_id > 0]
    if len(favorite_user_id) == 0:
        return []

    # What movies do these users like
    probs_users_embeddings = users_matrics[favorite_user_id - 1].reshape([-1, feature_dim])
    probs_users_embeddings = probs_users_embeddings / np.sqrt(np.sum(np.square(probs_users_embeddings), axis=1, keepdims=True))

    norm_movie_matrics = np.sqrt(np.sum(np.square(movie_matrics), axis=1)).reshape(num_movies, 1)
    normalized_movie_matrics = movie_matrics / norm_movie_matrics
    probs_similarity = np.matmul(probs_users_embeddings, np.transpose(normalized_movie_matrics))
    p = np.argmax(probs_similarity, 1)

    results = set()
    target_count = min(5, len(p))
    while len(results) < target_count:
        c = p[random.randrange(len(p))]
        results.add(c)
    final_results = [movies_orig[val] for val in results]
    return final_results
