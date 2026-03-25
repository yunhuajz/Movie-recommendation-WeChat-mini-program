"""NCF (Neural Collaborative Filtering) recommender implementation."""
import os
import sys
import numpy as np
import torch
from typing import List, Dict, Any
from .base import Recommender

# Add project root to path for importing learning module
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from learning.models.ncf_model import NCFModel, NUM_USERS

# Import Django models for database queries
from connTest.models import Movie


class NCFRecommender(Recommender):
    """Neural Collaborative Filtering recommender using NCF model."""

    def __init__(self, model_path: str):
        """Initialize NCF recommender with trained model.

        Args:
            model_path: Path to the NCF model checkpoint (.pth file)
        """
        self._model = NCFModel.load(model_path)
        self._model.eval()  # Set to evaluation mode
        self._model_name = "NCF"

    def predict_rating(self, user_id: int, movie_id: int) -> float:
        """Predict rating using NCF model.

        Args:
            user_id: Original user ID (1-indexed)
            movie_id: Original movie ID (1-indexed)

        Returns:
            Predicted rating in range [1.0, 5.0]
        """
        with torch.no_grad():
            return self._model.predict_rating(user_id, movie_id)

    def predict_batch(self, user_ids: List[int], movie_ids: List[int]) -> np.ndarray:
        """Batch predict ratings for efficiency.

        Args:
            user_ids: List of user IDs
            movie_ids: List of movie IDs (same length as user_ids)

        Returns:
            Array of predicted ratings
        """
        with torch.no_grad():
            return self._model.predict_batch(user_ids, movie_ids)

    def recommend_for_movie(self, movie_id: int, top_k: int = 5) -> List[Dict[str, Any]]:
        """Recommend movies based on collaborative filtering (user-based)."""
        # Get all valid movie IDs from the model's item_id_map
        all_movie_ids = list(self._model.item_id_map.keys())

        print(f"DEBUG: movie_id={movie_id}, all_movie_ids count={len(all_movie_ids)}")
        print(f"DEBUG: item_id_map type={type(self._model.item_id_map)}, sample keys={list(self._model.item_id_map.keys())[:5] if all_movie_ids else 'empty'}")

        if movie_id not in all_movie_ids:
            print(f"DEBUG: movie_id {movie_id} not in item_id_map")
            return []

        # Sample representative users
        sample_user_ids = list(range(1, min(1001, NUM_USERS + 1), 10))
        print(f"DEBUG: sample_user_ids count={len(sample_user_ids)}, first 5={sample_user_ids[:5]}")

        # Batch predict ratings for source movie across sample users
        source_movie_ids = [movie_id] * len(sample_user_ids)
        ratings = self.predict_batch(sample_user_ids, source_movie_ids)
        print(f"DEBUG: ratings shape={ratings.shape}, sample values={ratings[:5]}")

        # Find users who would rate this movie highly
        interested_users = [
            uid for uid, rating in zip(sample_user_ids, ratings)
            if rating > 3.5
        ]
        print(f"DEBUG: interested_users count={len(interested_users)}, first 5={interested_users[:5] if interested_users else 'empty'}")

        if not interested_users:
            interested_users = list(range(1, 51))

        # Limit to top 50 interested users
        interested_users = interested_users[:50]

        # Batch predict: create all user-movie pairs for batch prediction
        candidate_movies = [mid for mid in all_movie_ids if mid != movie_id]
        user_ids_batch = []
        movie_ids_batch = []

        for uid in interested_users:
            for mid in candidate_movies:
                user_ids_batch.append(uid)
                movie_ids_batch.append(mid)

        # Batch prediction (process in chunks to avoid memory issues)
        chunk_size = 5000
        movie_scores = {}

        for i in range(0, len(user_ids_batch), chunk_size):
            chunk_users = user_ids_batch[i:i + chunk_size]
            chunk_movies = movie_ids_batch[i:i + chunk_size]
            chunk_ratings = self.predict_batch(chunk_users, chunk_movies)

            for uid, mid, pred in zip(chunk_users, chunk_movies, chunk_ratings):
                if mid in movie_scores:
                    movie_scores[mid] = max(movie_scores[mid], pred)
                else:
                    movie_scores[mid] = pred

        # Sort by predicted rating and get top_k
        sorted_movies = sorted(movie_scores.items(), key=lambda x: x[1], reverse=True)
        top_movies = sorted_movies[:top_k]

        # Build response with movie metadata (use prefetch_related for efficiency)
        from django.db.models import Prefetch
        movie_ids = [mid for mid, _ in top_movies]
        movies_data = {m.movie_id: m for m in Movie.objects.prefetch_related('genres').filter(movie_id__in=movie_ids)}

        results = []
        for mid, score in top_movies:
            movie = movies_data.get(mid)
            if movie:
                title = movie.title
                genres = [g.name for g in movie.genres.all()]
            else:
                title = f"Movie {mid}"
                genres = []
            results.append({
                'movie_id': int(mid),
                'title': title,
                'genres': genres,
                'predicted_rating': float(round(score, 2))
            })

        return results

    def recommend_similar_movies(self, movie_id: int, top_k: int = 5) -> List[Dict[str, Any]]:
        """Recommend similar movies based on predicted rating patterns (content-based).

        Strategy: Find movies that have similar predicted rating patterns
        across a sample of users. Movies that receive similar predicted
        ratings from the same users are considered similar.

        Args:
            movie_id: Source movie ID (1-indexed)
            top_k: Number of recommendations

        Returns:
            List of similar movies with metadata, sorted by similarity score
        """
        # Get all valid movie IDs from the model's item_id_map
        all_movie_ids = list(self._model.item_id_map.keys())

        if movie_id not in all_movie_ids:
            return []

        # Sample users to compare rating patterns
        sample_user_ids = list(range(1, min(501, NUM_USERS + 1), 5))

        # Batch predict ratings for source movie across sample users
        source_movie_ids = [movie_id] * len(sample_user_ids)
        source_ratings = self.predict_batch(sample_user_ids, source_movie_ids)

        # Batch predict ratings for all other movies
        candidate_movies = [mid for mid in all_movie_ids if mid != movie_id]

        # Build rating matrix for all candidate movies
        rating_matrix = np.zeros((len(candidate_movies), len(sample_user_ids)))

        # Process in batches to avoid memory issues
        for i, mid in enumerate(candidate_movies):
            movie_ids_batch = [mid] * len(sample_user_ids)
            ratings = self.predict_batch(sample_user_ids, movie_ids_batch)
            rating_matrix[i, :] = ratings

        # Compute cosine similarity in vectorized way
        source_norm = np.linalg.norm(source_ratings)
        other_norms = np.linalg.norm(rating_matrix, axis=1)

        # Compute dot products (vectorized)
        dot_products = np.dot(rating_matrix, source_ratings)

        # Compute similarities
        similarities = np.zeros(len(candidate_movies))
        for i in range(len(candidate_movies)):
            if source_norm > 0 and other_norms[i] > 0:
                similarities[i] = dot_products[i] / (source_norm * other_norms[i])

        # Sort by similarity and get top_k
        movie_similarity_pairs = list(zip(candidate_movies, similarities))
        movie_similarity_pairs.sort(key=lambda x: x[1], reverse=True)
        top_movies = movie_similarity_pairs[:top_k]

        # Build response with movie metadata (use prefetch_related for efficiency)
        from django.db.models import Prefetch
        movie_ids = [mid for mid, _ in top_movies]
        movies_data = {m.movie_id: m for m in Movie.objects.prefetch_related('genres').filter(movie_id__in=movie_ids)}

        results = []
        for mid, similarity in top_movies:
            movie = movies_data.get(mid)
            if movie:
                title = movie.title
                genres = [g.name for g in movie.genres.all()]
            else:
                title = f"Movie {mid}"
                genres = []
            results.append({
                'movie_id': mid,
                'title': title,
                'genres': genres,
                'similarity_score': round(float(similarity), 4)
            })

        return results

    @property
    def model_name(self) -> str:
        """Return model identifier."""
        return self._model_name
