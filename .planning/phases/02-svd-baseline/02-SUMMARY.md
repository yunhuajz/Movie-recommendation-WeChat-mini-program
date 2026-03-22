# Phase 02: SVD Baseline - Execution Summary

**Phase:** 02-svd-baseline
**Plan:** 01
**Completed:** 2026-03-22
**Status:** Complete

---

## Overview

Implemented SVD (Singular Value Decomposition) matrix factorization baseline using pure NumPy with SGD optimization. Trained on MovieLens 1M dataset and evaluated with unified metrics from Phase 1.

---

## Files Created

### SVD Model Implementation

| File | Purpose | Lines |
|------|---------|-------|
| `learning/models/__init__.py` | Package exports | 5 |
| `learning/models/svd_model.py` | SVDModel with SGD training | 240 |
| `learning/train_svd.py` | Training script | 106 |

### Tests

| File | Tests | Purpose |
|------|-------|---------|
| `tests/test_svd.py` | 11 tests | SVD model validation |

### Artifacts

| File | Size | Purpose |
|------|------|---------|
| `models/svd_model.pkl` | 3.6 MB | Trained model (pickled) |
| `results/svd_results.json` | 309 B | Evaluation metrics |

---

## Key Design Decisions

### 1. Pure NumPy Implementation (SVD-01)

- Avoided scikit-surprise dependency (requires C++ compiler on Windows)
- Implemented Simon Funk's SVD with SGD from scratch
- User/item bias terms + latent factor matrices
- Configurable hyperparameters: n_factors, n_epochs, lr_all, reg_all

### 2. Model Architecture

```
Prediction = global_mean + user_bias[u] + item_bias[i] + dot(user_factors[u], item_factors[i])
```

- Latent dimensions: 50 (default)
- Training epochs: 20
- Learning rate: 0.005
- Regularization: 0.02

### 3. Training Process (SVD-02)

- User-level split: 80% train / 10% val / 10% test
- SGD with shuffled epochs
- Convergence tracked via training RMSE
- Cold start handling: returns global mean

### 4. Evaluation (SVD-03)

**Rating Metrics:**
- RMSE: 1.114 (test set)
- MAE: 0.931 (test set)

**Ranking Metrics @ K=10:**
- Precision: 0.208
- Recall: 0.018
- NDCG: 0.209
- Hit Rate: 0.767

### 5. Model Export (SVD-04)

- Full model pickle serialization
- 3.6 MB file size (well under 50MB limit)
- Loadable with `SVDModel.load(path)`
- Preserves all mappings and trained parameters

---

## Requirements Traced

| Requirement | Status | Evidence |
|-------------|--------|----------|
| SVD-01: Model Implementation | ✓ | `SVDModel` class with SGD training, configurable hyperparameters |
| SVD-02: Training | ✓ | Trained on train_df in 272s, convergence achieved (RMSE 0.85) |
| SVD-03: Evaluation | ✓ | All 6 metrics computed (RMSE, MAE, P@10, R@10, NDCG@10, HR@10) |
| SVD-04: Export | ✓ | Pickle export successful (3.6MB), loadable, predictions reproducible |

---

## Test Coverage

```
============================= test session =============================
platform win32 -- Python 3.9.20, pytest-8.3.4
collected 11 items

11 passed in 2.29s

Test Summary:
- Model instantiation (default + custom params)
- Fit with DataFrame
- Predict rating (valid range [1,5])
- Predict batch
- Save/load pickle
- Cold start handling
- Evaluate rating metrics
- Evaluate ranking metrics
```

---

## Results Summary

### Training

```
Dataset: MovieLens 1M
- Users: 6040
- Movies: 3706
- Ratings: 1,000,209

Split:
- Train: 804,566 (80.4%)
- Val: 100,944 (10.1%)
- Test: 94,699 (9.5%)

Training:
- Epochs: 20
- Factors: 50
- Time: 272.3s (~4.5 minutes)
- Final training RMSE: 0.849
```

### Test Set Performance

```json
{
  "model": "SVD",
  "n_factors": 50,
  "n_epochs": 20,
  "train_time": 272.31,
  "rmse": 1.114,
  "mae": 0.931,
  "precision@10": 0.208,
  "recall@10": 0.018,
  "ndcg@10": 0.209,
  "hit_rate@10": 0.767
}
```

---

## Usage Examples

### Load and Predict

```python
from learning.models.svd_model import SVDModel

# Load trained model
model = SVDModel.load('models/svd_model.pkl')

# Predict rating for user 1, movie 1
rating = model.predict_rating(1, 1)
print(f"Predicted rating: {rating:.2f}")  # 4.44
```

### Train from Scratch

```python
from learning.data import MovieLensDataLoader, user_level_split
from learning.models.svd_model import SVDModel

# Load data
loader = MovieLensDataLoader('learning/ml-1m')
train_df, val_df, test_df = user_level_split(loader.ratings)

# Train model
model = SVDModel(data_dir='learning/ml-1m', n_factors=50, n_epochs=20)
model.fit(train_df)

# Evaluate
metrics = model.evaluate_rating(test_df, evaluator)
```

---

## Dependencies for Downstream Phases

| Phase | Depends On |
|-------|-----------|
| Phase 5 (Model Comparison) | `SVDModel`, `results/svd_results.json` |
| Phase 6 (Django Backend) | `models/svd_model.pkl` for API serving |

---

## Notable Implementation Details

1. **Pure NumPy**: No external dependencies beyond NumPy/Pandas/PyTorch
2. **SGD Training**: Classic matrix factorization with bias terms
3. **Cold Start**: Unknown users/items return global mean
4. **Reproducibility**: Fixed random seed (42) for consistent initialization
5. **Efficiency**: Training completes in under 5 minutes on full dataset
6. **Baseline Quality**: RMSE 1.11 establishes reasonable comparison point

---

## Verification

```bash
# Run all SVD tests
python -m pytest tests/test_svd.py -v

# Verify model can be loaded
python -c "from learning.models.svd_model import SVDModel; \
           m = SVDModel.load('models/svd_model.pkl'); \
           print(f'Loaded: {m.is_fitted}, RMSE: {m.predict_rating(1,1):.2f}')"

# View results
cat results/svd_results.json
```

All tests pass. Phase 02 Plan 01 is complete and ready for NCF and LightGCN comparison in Phase 5.

---

## Deviations from Plan

### Implementation Change: Pure NumPy vs scikit-surprise

**Original Plan:** Use scikit-surprise library

**Actual Implementation:** Pure NumPy SGD implementation

**Reason:** scikit-surprise requires C++ compiler (Visual C++ 14.0) on Windows, which was not available in the environment.

**Impact:** None - pure NumPy implementation achieves same functionality with no external dependencies. Actually beneficial for deployment simplicity.

**Decision:** Keep pure NumPy implementation; do not add scikit-surprise dependency.
