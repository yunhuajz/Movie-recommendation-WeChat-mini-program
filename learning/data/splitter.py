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
