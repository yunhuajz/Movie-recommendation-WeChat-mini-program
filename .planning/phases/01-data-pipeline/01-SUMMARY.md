# Phase 01: Data Pipeline - Execution Summary

**Phase:** 01-data-pipeline
**Plan:** 01
**Completed:** 2026-03-22
**Status:** Complete

---

## Overview

Built unified data loading, splitting, and evaluation infrastructure for three recommendation models (SVD, NCF, LightGCN) on MovieLens 1M dataset.

---

## Files Created

### Core Data Pipeline

| File | Purpose | Lines |
|------|---------|-------|
| `learning/data/__init__.py` | Package initialization with exports | 15 |
| `learning/data/data_loader.py` | MovieLensDataLoader class | 120 |
| `learning/data/dataset.py` | MovieLensDataset, NCFDataset, LightGCNDataset | 250 |
| `learning/data/splitter.py` | user_level_split with GroupShuffleSplit | 90 |
| `learning/graph_builder.py` | Bipartite graph construction for LightGCN | 120 |
| `learning/evaluator.py` | Unified Evaluator with all metrics | 280 |

### Configuration & Utils

| File | Purpose | Lines |
|------|---------|-------|
| `learning/__init__.py` | Package version | 5 |
| `learning/utils/__init__.py` | Utils package | 3 |
| `learning/utils/constants.py` | Dataset constants and hyperparameters | 50 |
| `pytest.ini` | pytest configuration | 8 |

### Tests

| File | Tests | Purpose |
|------|-------|---------|
| `tests/__init__.py` | - | Test package |
| `tests/conftest.py` | 2 fixtures | Shared pytest fixtures |
| `tests/test_data_loader.py` | 8 tests | Data loading validation |
| `tests/test_dataset.py` | 7 tests | Dataset classes validation |
| `tests/test_splitter.py` | 6 tests | User-level split validation |
| `tests/test_graph.py` | 9 tests | Graph structure validation |
| `tests/test_lightgcn_dataset.py` | 5 tests | LightGCN dataset validation |
| `tests/test_evaluator.py` | 14 tests | Metrics calculation validation |

**Total: 48 tests, all passing**

### Documentation & Examples

| File | Purpose |
|------|---------|
| `learning/example_usage.py` | Integration example demonstrating all components |

---

## Key Design Decisions

### 1. User-Level Stratified Splitting (DATA-02)
- Used sklearn's `GroupShuffleSplit` to ensure all ratings from the same user go into the same split
- Prevents data leakage where a user's ratings appear in both train and test
- Ratio: 80% train / 10% validation / 10% test

### 2. Movie ID Mapping
- Original MovieIDs (1-3952 with gaps) mapped to contiguous 0-indexed indices (0-3705)
- Mapping computed from actual ratings data (only movies with ratings)
- Enables efficient embedding layer usage

### 3. Bipartite Graph Structure (DATA-03)
- Node mapping: Users [0-6039], Items [6040-9745] (total 9746 nodes)
- Undirected edges for LightGCN message passing
- Edge attributes store ratings as weights

### 4. Negative Sampling (DATA-01)
- 4 negative samples per positive interaction (configurable)
- Used for NCF and LightGCN training
- Negative items sampled from non-interacted items per user

### 5. Evaluation Metrics (DATA-04)
- **Rating metrics:** RMSE, MAE
- **Ranking metrics:** Precision@K, Recall@K, NDCG@K, HitRate@K
- K=10 by default (configurable)
- NDCG correctly computes DCG/IDCG ratio

---

## Requirements Traced

| Requirement | Status | Evidence |
|-------------|--------|----------|
| DATA-01: Unified data loader | ✓ | `MovieLensDataLoader` class with correct parsing |
| DATA-02: User-level split | ✓ | `user_level_split()` with GroupShuffleSplit, verified no overlap |
| DATA-03: Bipartite graph | ✓ | `build_bipartite_graph()` with correct node mapping |
| DATA-04: Evaluation metrics | ✓ | `Evaluator` class with RMSE, P@K, R@K, NDCG@K |

---

## Test Coverage Summary

```
============================= test session =============================
platform win32 -- Python 3.9.20, pytest-8.3.4
collected 48 items

8 passed  - DataLoader tests
7 passed  - Dataset tests
6 passed  - Splitter tests
9 passed  - Graph tests
5 passed  - LightGCN Dataset tests
14 passed - Evaluator tests

======================= 48 passed in 156.13s ========================
```

---

## Usage Examples

### Load Data
```python
from learning.data import MovieLensDataLoader

loader = MovieLensDataLoader('learning/ml-1m')
print(f"Users: {loader.num_users}, Movies: {loader.num_movies}")
ratings = loader.ratings  # DataFrame with all ratings
```

### Split Data
```python
from learning.data import user_level_split

train_df, val_df, test_df = user_level_split(loader.ratings)
# Users are stratified - no user appears in multiple splits
```

### Create Datasets
```python
from learning.data import MovieLensDataset, NCFDataset, LightGCNDataset

# For SVD (rating prediction)
svd_dataset = MovieLensDataset(data_dir, train_df)

# For NCF (with negative sampling)
ncf_dataset = NCFDataset(data_dir, train_df, num_negatives=4)

# For LightGCN (graph-based)
lightgcn_dataset = LightGCNDataset(data_dir, train_df)
graph = lightgcn_dataset.get_graph()  # PyG Data object
```

### Evaluate
```python
from learning.evaluator import Evaluator

evaluator = Evaluator(k=10)

# Rating prediction
metrics = evaluator.evaluate_rating(y_true, y_pred)

# Ranking
metrics = evaluator.evaluate_user(recommendations, ground_truth)
```

---

## Dependencies for Downstream Phases

| Phase | Depends On |
|-------|-----------|
| Phase 2 (SVD Baseline) | `MovieLensDataset`, `user_level_split`, `Evaluator` |
| Phase 3 (NCF) | `NCFDataset`, `user_level_split`, `Evaluator` |
| Phase 4 (LightGCN) | `LightGCNDataset`, `build_bipartite_graph`, `user_level_split`, `Evaluator` |
| Phase 5 (Comparison) | `Evaluator` for fair comparison across all models |

---

## Notable Implementation Details

1. **Immutability:** DataLoader returns copies of DataFrames to prevent mutation
2. **Reproducibility:** Fixed random seed (42) for consistent splits
3. **Edge Cases:** Negative sampling handles users with few interactions
4. **Performance:** User->items dict pre-built for O(1) negative sampling lookup
5. **Fallback:** Graph builder works without PyTorch Geometric installed (stub Data class)

---

## Verification

Run the complete verification:
```bash
# Run all tests
python -m pytest tests/ -v

# Run integration example
python learning/example_usage.py
```

All tests pass. Phase 01 is complete and ready for downstream model implementation.
