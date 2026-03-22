"""Global recommender registry with singleton pattern."""
import os
from typing import Optional
from .base import Recommender

_recommender_instance: Optional[Recommender] = None


def initialize_recommender(model_path: Optional[str] = None) -> Recommender:
    """Initialize global recommender singleton.

    This function should be called once at Django startup via AppConfig.ready().

    Args:
        model_path: Path to model checkpoint. If None, uses NCF_MODEL_PATH
                   environment variable or defaults to 'models/ncf_model.pth'

    Returns:
        Initialized recommender instance

    Raises:
        RuntimeError: If model fails to load
    """
    global _recommender_instance

    if _recommender_instance is not None:
        return _recommender_instance

    if model_path is None:
        model_path = os.environ.get('NCF_MODEL_PATH', 'models/ncf_model.pth')

    # Make absolute path from project root
    if not os.path.isabs(model_path):
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
        model_path = os.path.join(project_root, model_path)

    if not os.path.exists(model_path):
        raise RuntimeError(f"NCF model not found at: {model_path}. "
                         f"Set NCF_MODEL_PATH environment variable or ensure model exists.")

    from .ncf_recommender import NCFRecommender
    _recommender_instance = NCFRecommender(model_path)

    return _recommender_instance


def get_recommender() -> Recommender:
    """Get the global recommender instance.

    Returns:
        The initialized recommender singleton

    Raises:
        RuntimeError: If recommender has not been initialized
    """
    global _recommender_instance

    if _recommender_instance is None:
        raise RuntimeError(
            "Recommender not initialized. "
            "Ensure AppConfig.ready() calls initialize_recommender()."
        )

    return _recommender_instance


def get_model_name() -> str:
    """Get the name of the currently loaded model."""
    recommender = get_recommender()
    return recommender.model_name
