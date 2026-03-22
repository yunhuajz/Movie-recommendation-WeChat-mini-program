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

    def recommend_for_movie(self, movie_id: int, top_k: int = 5) -> List[Dict[str, Any]]:
        """Recommend movies based on collaborative filtering (user-based).

        Strategy: Find representative users who would like this movie,
        then predict what other movies they would rate highly.
        Uses NCF model predictions for ranking.

        Args:
            movie_id: Source movie ID (1-indexed)
            top_k: Number of recommendations

        Returns:
            List of recommended movies with metadata, sorted by predicted rating
        """
        # Get all valid movie IDs from the model's item_id_map
        all_movie_ids = list(self._model.item_id_map.keys())

        if movie_id not in all_movie_ids:
            return []

        # Sample representative users (use users who have interacted with the system)
        sample_user_ids = list(range(1, min(1001, NUM_USERS + 1), 10))  # Sample every 10th user

        # Find users who would rate this movie highly (predicted rating > 3.5)
        interested_users = []
        for user_id in sample_user_ids:
            pred_rating = self.predict_rating(user_id, movie_id)
            if pred_rating > 3.5:
                interested_users.append(user_id)

        if not interested_users:
            # Fallback: use first 50 users
            interested_users = list(range(1, 51))

        # For interested users, predict ratings for all movies
        movie_scores = {}
        for uid in interested_users[:50]:  # Limit to top 50 interested users
            for mid in all_movie_ids:
                if mid == movie_id:
                    continue  # Skip the source movie
                pred = self.predict_rating(uid, mid)
                if mid in movie_scores:
                    movie_scores[mid] = max(movie_scores[mid], pred)  # Take max across users
                else:
                    movie_scores[mid] = pred

        # Sort by predicted rating and get top_k
        sorted_movies = sorted(movie_scores.items(), key=lambda x: x[1], reverse=True)
        top_movies = sorted_movies[:top_k]

        # Build response with movie metadata
        results = []
        for mid, score in top_movies:
            try:
                movie = Movie.objects.get(pk=mid)
                title = movie.title
                genres = [g.name for g in movie.genres.all()]
            except Movie.DoesNotExist:
                title = f"Movie {mid}"
                genres = []
            results.append({
                'movie_id': mid,
                'title': title,
                'genres': genres,
                'predicted_rating': round(score, 2)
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
        sample_user_ids = list(range(1, min(501, NUM_USERS + 1), 5))  # Sample every 5th user

        # Get predicted ratings for source movie across sample users
        source_ratings = []
        for user_id in sample_user_ids:
            pred = self.predict_rating(user_id, movie_id)
            source_ratings.append(pred)
        source_ratings = np.array(source_ratings)

        # Compare rating patterns with other movies
        movie_similarities = {}
        for mid in all_movie_ids:
            if mid == movie_id:
                continue

            # Get predicted ratings for this movie across same users
            other_ratings = []
            for user_id in sample_user_ids:
                pred = self.predict_rating(user_id, mid)
                other_ratings.append(pred)
            other_ratings = np.array(other_ratings)

            # Compute cosine similarity between rating vectors
            dot_product = np.dot(source_ratings, other_ratings)
            norm_source = np.linalg.norm(source_ratings)
            norm_other = np.linalg.norm(other_ratings)

            if norm_source > 0 and norm_other > 0:
                similarity = dot_product / (norm_source * norm_other)
                movie_similarities[mid] = float(similarity)

        # Sort by similarity and get top_k
        sorted_movies = sorted(movie_similarities.items(), key=lambda x: x[1], reverse=True)
        top_movies = sorted_movies[:top_k]

        # Build response with movie metadata
        results = []
        for mid, similarity in top_movies:
            try:
                movie = Movie.objects.get(pk=mid)
                title = movie.title
                genres = [g.name for g in movie.genres.all()]
            except Movie.DoesNotExist:
                title = f"Movie {mid}"
                genres = []
            results.append({
                'movie_id': mid,
                'title': title,
                'genres': genres,
                'similarity_score': round(similarity, 4)
            })

        return results

    @property
    def model_name(self) -> str:
        """Return model identifier."""
        return self._model_name
