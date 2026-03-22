# Phase 3: NCF Neural Model - Context

**Gathered:** 2026-03-22
**Status:** Ready for planning

<domain>
## Phase Boundary

PyTorch implementation of Neural Collaborative Filtering (NCF) model. This phase delivers a deep learning recommendation model using user/item embeddings and multi-layer perceptron (MLP) to capture non-linear user-item interactions.

**Scope includes:**
- NCF model implementation (NeuMF architecture: GMF + MLP)
- Training with MSE loss for rating prediction
- Evaluation using unified metrics from Phase 1
- Model export to PyTorch .pth format

**Scope excludes:**
- Real-time or online training (static dataset training only)
- Hyperparameter search (manual tuning per requirements)
- Model serving/inference optimization (in API phase)

**Success criteria:**
1. NCF achieves better test RMSE than SVD baseline (target: < 1.0)
2. Ranking metrics (Precision@10, Recall@10, NDCG@10) exceed SVD
3. Model trains within reasonable time (< 30 minutes on CPU)
4. Model exports cleanly to .pth format for API integration

</domain>

<decisions>
## Implementation Decisions

### NCF Architecture
- **Variant:** NeuMF (GMF + MLP combined)
  - GMF branch: Element-wise product of user/item embeddings (linear interaction)
  - MLP branch: Non-linear interaction via fully-connected layers
  - Final prediction: Concatenate GMF and MLP outputs through final layer
- **Embedding dimension:** 64 (balanced capacity and efficiency)
- **MLP structure:** [64, 32, 16] — 3 hidden layers
  - Input: Concatenated user + item embeddings (128-dim)
  - Layer 1: 128 → 64 with ReLU
  - Layer 2: 64 → 32 with ReLU
  - Layer 3: 32 → 16 with ReLU
  - Output concatenated with GMF (64-dim) → final prediction layer

### Loss Function
- **Loss type:** MSE (Mean Squared Error)
- **Rationale:** Directly optimizes for rating prediction, fair comparison with SVD baseline
- **Alternative considered:** BPR and BCE (better for ranking, but different optimization target)
- **L2 regularization:** Via optimizer weight_decay (1e-4) to prevent overfitting

### Training Strategy
- **Epochs:** 20 (with early stopping)
- **Optimizer:** Adam with learning rate 0.001
  - Beta1=0.9, Beta2=0.999 (default)
  - Weight decay: 1e-4 for L2 regularization
- **Early stopping:** Monitor validation loss, patience=3 epochs
  - Stop if no improvement for 3 consecutive epochs
  - Restore best model weights
- **Batch size:** 256 (configurable, may adjust based on memory)
- **Negative sampling:** 4 negatives per positive (from Phase 1)
  - Sample from non-interacted items per batch
  - Label negatives as rating=0 for MSE loss

### Model Interface
- Follow same pattern as SVDModel for consistency:
  - `fit(train_df)` — Train on ratings DataFrame
  - `predict_rating(user_id, movie_id)` — Single rating prediction
  - `predict_batch(user_ids, movie_ids)` — Batch prediction
  - `evaluate_rating(test_df, evaluator)` — Compute RMSE/MAE
  - `evaluate_ranking(test_df, evaluator, k=10)` — Compute ranking metrics
  - `save(path)` — Save state_dict + config
  - `load(path)` — Load and reconstruct model

### Claude's Discretion
- Exact initialization scheme for embeddings (Xavier/He initialization)
- Dropout rate (if any) in MLP layers
- Batch normalization usage
- Learning rate scheduler (optional)
- Exact negative sampling implementation details
- Test-time inference optimization

</decisions>

<specifics>
## Specific Ideas

- "NeuMF should clearly beat SVD to justify deep learning complexity"
- "Keep model interface consistent with SVDModel for easy comparison"
- "Target training time under 30 minutes on CPU for quick iteration"

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### NCF Model Design
- `.planning/REQUIREMENTS.md` §NCF-01~05 — NCF requirements specification
- He et al. "Neural Collaborative Filtering" (WWW 2017) — Original NCF paper architecture

### Existing Code (MUST follow patterns)
- `learning/models/svd_model.py` — Model interface pattern to follow
- `learning/evaluator.py` — Unified evaluation metrics
- `learning/data/dataset.py` — MovieLensDataset, NCFDataset for data loading
- `learning/data/splitter.py` — user_level_split for train/val/test

### Data Pipeline
- `learning/ml-1m/ratings.dat` — Rating data format
- Phase 1 CONTEXT.md — Data split strategy, negative sampling ratio

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `learning/models/__init__.py` — Package structure established
- `learning/models/svd_model.py` — Interface template (fit, predict, evaluate, save, load)
- `learning/evaluator.py` — Evaluator class with RMSE, MAE, Precision@K, Recall@K, NDCG@K
- `learning/data/dataset.py` — MovieLensDataLoader, NCFDataset with negative sampling
- `learning/train_svd.py` — Training script pattern to follow

### Established Patterns
- Model files in `learning/models/{model_name}_model.py`
- Training scripts as `learning/train_{model}.py`
- Tests in `tests/test_{model}.py`
- Model exports to `models/{model}_model.pth`
- Results saved to `results/{model}_results.json`
- All models use unified Evaluator for fair comparison
- PyTorch nn.Module-based model classes

### Integration Points
- NCFModel will integrate with:
  - `learning/data/dataset.py` — NCFDataset for batch loading with negatives
  - `learning/evaluator.py` — Same evaluation as SVD
  - `learning/train_ncf.py` — Training script following SVD pattern
  - Phase 5 comparison script — Load and compare all three models

### Technical Notes
- MovieLens 1M: 6040 users, 3706 movies
- User/item IDs need mapping to continuous indices (0-based)
- SVD baseline: RMSE=1.114, training time=272s
- NCF should target better RMSE with similar or less training time
- GPU optional but not required (CPU training acceptable)

</code_context>

<deferred>
## Deferred Ideas

- BPR loss implementation (can be added as variant later)
- Attention mechanisms in NCF (out of scope, would be new model)
- Multi-task learning (joint rating + ranking) — complex, defer to future
- Pre-training embeddings from SVD — interesting but not core requirement

</deferred>

---

*Phase: 03-ncf-neural-model*
*Context gathered: 2026-03-22*
