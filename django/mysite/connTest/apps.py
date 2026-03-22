"""Django AppConfig with eager model initialization."""
from django.apps import AppConfig
import logging

logger = logging.getLogger(__name__)


class ConntestConfig(AppConfig):
    """Configuration for connTest application."""
    name = 'connTest'
    verbose_name = 'Movie Recommendation API'

    def ready(self):
        """Called when Django application registry is fully populated.

        Initializes the global NCF recommender model to avoid
        per-request loading overhead.
        """
        import os

        # Skip recommender initialization during migrations
        if os.environ.get('DJANGO_SKIP_RECOMMENDER_INIT'):
            return

        # Import here to avoid loading at module level when skipped
        from .recommender.registry import initialize_recommender

        # Get model path from environment or use default
        model_path = os.environ.get('NCF_MODEL_PATH', 'models/ncf_model.pth')

        try:
            recommender = initialize_recommender(model_path)
            logger.info(f"Successfully loaded {recommender.model_name} model from {model_path}")
        except Exception as e:
            logger.error(f"Failed to initialize recommender: {e}")
            # Re-raise to fail fast - Django won't start without the model
            raise RuntimeError(f"Cannot start Django: {e}")
