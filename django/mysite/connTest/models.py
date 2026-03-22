"""Django models for movie recommendation system."""
from django.db import models
from django.utils import timezone


class Genre(models.Model):
    """Movie genre/category.

    Examples: Action, Comedy, Drama, etc.
    Movies can have multiple genres (many-to-many relationship).
    """
    name = models.CharField(max_length=50, unique=True, help_text="Genre name (e.g., Action, Comedy)")

    class Meta:
        ordering = ['name']
        verbose_name = 'Genre'
        verbose_name_plural = 'Genres'

    def __str__(self):
        return self.name

    def to_dict(self):
        """Serialize to dictionary for API responses."""
        return {
            'id': self.id,
            'name': self.name
        }


class Movie(models.Model):
    """Movie entity from MovieLens dataset.

    movie_id is the primary key and corresponds to MovieLens movie IDs.
    Movies have a many-to-many relationship with genres.
    """
    movie_id = models.IntegerField(primary_key=True, help_text="MovieLens movie ID (1-indexed)")
    title = models.CharField(max_length=200, help_text="Movie title")
    year = models.IntegerField(null=True, blank=True, help_text="Release year")
    genres = models.ManyToManyField(Genre, related_name='movies', blank=True, help_text="Movie genres")

    class Meta:
        ordering = ['movie_id']
        verbose_name = 'Movie'
        verbose_name_plural = 'Movies'
        indexes = [
            models.Index(fields=['year']),
        ]

    def __str__(self):
        if self.year:
            return f"{self.title} ({self.year})"
        return self.title

    def to_dict(self, include_genres=True):
        """Serialize to dictionary for API responses.

        Args:
            include_genres: Whether to include genre names in output

        Returns:
            Dictionary with movie data
        """
        data = {
            'movie_id': self.movie_id,
            'title': self.title,
            'year': self.year,
        }
        if include_genres:
            data['genres'] = [g.name for g in self.genres.all()]
        return data

    def get_genre_names(self):
        """Get list of genre names as strings."""
        return [genre.name for genre in self.genres.all()]


class RecommendationHistory(models.Model):
    """Track recommendations made to users.

    Stores one record per recommended movie (not per request).
    user_id is a client-generated UUID stored in WeChat local storage.
    """
    user_id = models.CharField(
        max_length=36,
        db_index=True,
        help_text="Client-generated UUID from WeChat storage"
    )
    movie_id = models.IntegerField(
        help_text="Recommended movie ID (MovieLens ID)"
    )
    source_movie_id = models.IntegerField(
        help_text="Movie that triggered this recommendation"
    )
    model_name = models.CharField(
        max_length=20,
        help_text="Name of recommendation model used (e.g., NCF)"
    )
    timestamp = models.DateTimeField(
        default=timezone.now,
        db_index=True,
        help_text="When the recommendation was made"
    )

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Recommendation History'
        verbose_name_plural = 'Recommendation Histories'
        indexes = [
            models.Index(fields=['user_id', '-timestamp']),
            models.Index(fields=['movie_id']),
            models.Index(fields=['source_movie_id']),
        ]

    def __str__(self):
        return f"User {self.user_id} -> Movie {self.movie_id} ({self.model_name})"

    def to_dict(self, include_movie_data=False):
        """Serialize to dictionary for API responses.

        Args:
            include_movie_data: Whether to fetch and include movie details

        Returns:
            Dictionary with recommendation history data
        """
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'movie_id': self.movie_id,
            'source_movie_id': self.source_movie_id,
            'model_name': self.model_name,
            'timestamp': self.timestamp.isoformat(),
        }

        if include_movie_data:
            try:
                movie = Movie.objects.get(pk=self.movie_id)
                data['movie'] = movie.to_dict()
            except Movie.DoesNotExist:
                data['movie'] = None

        return data

    @classmethod
    def get_user_history(cls, user_id: str, limit: int = 50):
        """Get recommendation history for a user.

        Args:
            user_id: Client-generated UUID
            limit: Maximum number of records to return

        Returns:
            QuerySet of RecommendationHistory ordered by timestamp desc
        """
        return cls.objects.filter(user_id=user_id).order_by('-timestamp')[:limit]

    @classmethod
    def record_recommendation(cls, user_id: str, movie_id: int,
                              source_movie_id: int, model_name: str = 'NCF'):
        """Record a new recommendation.

        Args:
            user_id: Client-generated UUID
            movie_id: Recommended movie ID
            source_movie_id: Movie that triggered recommendation
            model_name: Model used for recommendation

        Returns:
            Created RecommendationHistory instance
        """
        return cls.objects.create(
            user_id=user_id,
            movie_id=movie_id,
            source_movie_id=source_movie_id,
            model_name=model_name
        )
