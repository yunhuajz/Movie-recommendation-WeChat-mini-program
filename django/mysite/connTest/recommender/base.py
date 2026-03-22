"""Abstract base class for recommendation strategies."""
from abc import ABC, abstractmethod
from typing import List, Dict, Any


class Recommender(ABC):
    """Abstract base class defining the recommendation interface.

    All concrete recommender implementations must inherit from this class
    and implement the abstract methods.
    """

    @abstractmethod
    def predict_rating(self, user_id: int, movie_id: int) -> float:
        """Predict rating for a user-movie pair.

        Args:
            user_id: Original user ID from dataset (1-indexed)
            movie_id: Original movie ID from dataset (1-indexed)

        Returns:
            Predicted rating in range [1.0, 5.0]
        """
        pass

    @abstractmethod
    def recommend_for_movie(self, movie_id: int, top_k: int = 5) -> List[Dict[str, Any]]:
        """Recommend movies based on a source movie (collaborative filtering).

        Uses the pattern: users who liked this movie also liked...

        Args:
            movie_id: Source movie ID (1-indexed)
            top_k: Number of recommendations to return

        Returns:
            List of movie dictionaries with keys: movie_id, title, genres, predicted_rating
        """
        pass

    @abstractmethod
    def recommend_similar_movies(self, movie_id: int, top_k: int = 5) -> List[Dict[str, Any]]:
        """Recommend similar movies (content-based/similarity-based).

        Uses movie features or embeddings to find similar movies.

        Args:
            movie_id: Source movie ID (1-indexed)
            top_k: Number of recommendations to return

        Returns:
            List of movie dictionaries with keys: movie_id, title, genres, similarity_score
        """
        pass

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Return the model identifier name."""
        pass
