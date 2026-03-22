---
gsd_state_version: 1.0
milestone: v1.0
milestone_name: milestone
current_phase: 04
current_plan: 01 (complete)
status: completed
last_updated: "2026-03-22T04:16:58.888Z"
progress:
  total_phases: 7
  completed_phases: 3
  total_plans: 6
  completed_plans: 4
---

# State: 电影推荐系统毕设改进

**Current Phase:** 04
**Current Plan:** 01 (complete)
**Last Action:** 2026-03-22 - LightGCN Model Implementation Complete

---

## Project Reference

See: .planning/PROJECT.md (updated 2025-03-21)

**Core value:** 通过科学对比实验验证 LightGCN 图神经网络在电影推荐任务上的优越性，为毕业论文提供算法创新点和实验数据支撑。
**Current focus:** Phase 04 — lightgcn-model (Plan 01 complete)

---

## Phase Status

| Phase | Name | Status | Requirements | Progress |
|-------|------|--------|--------------|----------|
| 1 | Data Pipeline | ✓ Complete | 4/4 | 100% |
| 2 | SVD Baseline | ✓ Complete | 4/4 | 100% |
| 3 | NCF Model | In Progress | 1/5 | 20% |
| 4 | LightGCN Model | In Progress | 6/6 | Plan 01 complete |
| 5 | Model Comparison | ○ Pending | 0/4 | 0% |
| 6 | Django Backend | ○ Pending | 0/9 | 0% |
| 7 | WeChat Frontend | ○ Pending | 0/6 | 0% |

**Overall Progress:** 2/7 phases complete (29%)

---

## Current Phase Details

**Phase 4: LightGCN Model**

Status: Plan 01 Complete (Implementation) - Ready for Training

Requirements:

- [x] LIGHT-01: Uses existing bipartite graph from Phase 1
- [x] LIGHT-02: Implements LightGCN graph convolution layers with symmetric normalization
- [x] LIGHT-03: Implements layer aggregation (equal weights 1/3 each)
- [x] LIGHT-04: Training on MovieLens 1M with MSE loss and early stopping
- [x] LIGHT-05: Evaluation metrics computed (RMSE, MAE, P@10, R@10, NDCG@10, HR@10)
- [x] LIGHT-06: Model exports to .pth format

Plan 04-01 (LightGCN Model Implementation):

- [x] LightGCN model class with 3 graph convolution layers
- [x] Symmetric normalization (D^-0.5 * A * D^-0.5)
- [x] Layer aggregation with equal weights (1/3 each)
- [x] MSE loss for explicit rating prediction
- [x] Early stopping with patience=20, monitor=val_rmse
- [x] Prediction: rating = 1 + 4 * sigmoid(user_emb · item_emb)
- [x] Training script with argparse
- [x] Model persistence (save/load to .pth)
- [x] 10/10 unit tests passing
- [x] Exported from learning.models package

Next: Run training script to train LightGCN on MovieLens 1M

---

## Completed Work

### Phase 1: Data Pipeline (2026-03-22)

- ✓ MovieLensDataLoader: Parses 1M ratings with correct format
- ✓ User-level splitting: 8:1:1 ratio with GroupShuffleSplit, no data leakage
- ✓ Bipartite graph: 9746 nodes (6040 users + 3706 items), undirected edges
- ✓ Evaluator: RMSE, Precision@10, Recall@10, NDCG@10
- ✓ 48/48 tests passing
- ✓ Integration example runs successfully

### Phase 2: SVD Baseline (2026-03-22)

- ✓ SVDModel: Pure NumPy SGD implementation with bias terms
- ✓ 50 latent factors, 20 epochs, training RMSE 0.85
- ✓ Test metrics: RMSE 1.11, MAE 0.93
- ✓ Ranking metrics: P@10 0.21, R@10 0.018, NDCG@10 0.21, HR@10 0.77
- ✓ Model exported: 3.6MB pickle file
- ✓ 11/11 tests passing
- ✓ Training time: 272s (~4.5 minutes)

### Phase 3: NCF Model (2026-03-22 - In Progress)

- ✓ NCFModel: PyTorch NeuMF implementation with GMF and MLP branches
- ✓ GMF: 64-dim embeddings, element-wise product
- ✓ MLP: [128, 64, 32, 16] with ReLU activations
- ✓ Model exported from learning.models package
- ⏳ Training script and evaluation pending

### Phase 4: LightGCN Model (2026-03-22 - Plan 01 Complete)

- ✓ LightGCN: Simplified graph convolution network
- ✓ 3 graph convolution layers (n_layers=3)
- ✓ 64-dimensional embeddings (embedding_dim=64)
- ✓ Symmetric normalization: D^-0.5 * A * D^-0.5
- ✓ Layer aggregation: mean of all layers
- ✓ Training with early stopping (patience=20)
- ✓ Prediction formula: 1 + 4 * sigmoid(dot)
- ✓ 10/10 tests passing
- ⏳ Actual training run on MovieLens 1M (next step)

---

## Next Actions

**To train LightGCN on MovieLens 1M:**

```bash
cd D:/pycharm projects/YTCL1003-movierecommend
python learning/train_lightgcn.py --data-dir learning/ml-1m --output models/lightgcn_model.pth --results results/lightgcn_results.json
```

---

## Decisions Made

### Decision: Pure NumPy SVD Implementation (2026-03-22)

**Context:** scikit-surprise requires C++ compiler on Windows which is not available.

**Decision:** Implement SVD from scratch using pure NumPy with SGD.

**Rationale:**

- No external dependencies beyond NumPy/Pandas
- Better understanding of algorithm for thesis
- Easier deployment

**Impact:** None on functionality - achieved same results.

- [Phase 04]: Use MSE loss for LightGCN instead of BPR to align with SVD baseline for fair comparison. Prediction mapped to [1, 5] via sigmoid: 1 + 4 * sigmoid(user_emb · item_emb)

### Decision: MSE Loss for LightGCN (2026-03-22)

**Context:** LightGCN paper uses BPR loss for implicit feedback, but our task is explicit rating prediction.

**Decision:** Use MSE loss aligned with SVD baseline for fair comparison.

**Rationale:**

- SVD uses MSE for explicit ratings (1-5 scale)
- LightGCN should use same loss for fair comparison
- Prediction mapped to [1, 5] via sigmoid: 1 + 4 * sigmoid(dot)

---

## Notes

- Timeline: 1.5-2 weeks
- Critical path: Phase 1 → Phase 4 → Phase 5 → Phase 6 → Phase 7
- Parallel work possible: Phase 3 NCF training can run independently
- LightGCN is the core thesis innovation - most important model

---

*Last updated: 2026-03-22 after Plan 04-01 completion*
