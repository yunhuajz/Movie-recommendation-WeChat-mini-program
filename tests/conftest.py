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
