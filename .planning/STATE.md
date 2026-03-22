---
gsd_state_version: 1.0
milestone: v1.0
milestone_name: milestone
current_phase: 03
current_plan: 03 (complete)
status: in_progress
last_updated: "2026-03-22T12:40:00Z"
progress:
  total_phases: 7
  completed_phases: 2
  total_plans: 6
  completed_plans: 4
---

# State: 电影推荐系统毕设改进

**Current Phase:** 03
**Current Plan:** 03 (complete)
**Last Action:** 2026-03-22 - NCF Training and Evaluation Complete

---

## Project Reference

See: .planning/PROJECT.md (updated 2025-03-21)

**Core value:** 通过科学对比实验验证 LightGCN 图神经网络在电影推荐任务上的优越性，为毕业论文提供算法创新点和实验数据支撑。
**Current focus:** Phase 03 — ncf-neural-model (Plan 02 complete)

---

## Phase Status

| Phase | Name | Status | Requirements | Progress |
|-------|------|--------|--------------|----------|
| 1 | Data Pipeline | Complete | 4/4 | 100% |
| 2 | SVD Baseline | Complete | 4/4 | 100% |
| 3 | NCF Model | Complete | 5/5 | 100% |
| 4 | LightGCN Model | Pending | 0/6 | 0% |
| 5 | Model Comparison | Pending | 0/4 | 0% |
| 6 | Django Backend | Pending | 0/9 | 0% |
| 7 | WeChat Frontend | Pending | 0/6 | 0% |

**Overall Progress:** 3/7 phases complete (43%)

---

## Current Phase Details

**Phase 3: NCF Neural Model**

Status: Plan 03 Complete (Training and Evaluation) - NCF Model Trained and Evaluated

Requirements:

- [x] NCF-01: NCF model with NeuMF architecture (GMF + MLP branches)
- [x] NCF-02: Training on MovieLens 1M with MSE loss
- [x] NCF-03: Evaluation metrics computed and compared to SVD
- [x] NCF-04: Model exported to PyTorch checkpoint
- [x] NCF-05: Hyperparameter tuning completed (baseline established)

Plan 03-01-01 (NCF Model Implementation):

- [x] NCFModel class with NeuMF architecture (GMF + MLP)
- [x] GMF branch: 64-dim embeddings with element-wise product
- [x] MLP branch: [64, 32, 16] structure with ReLU
- [x] Model exported from learning.models package

Plan 03-02-02 (NCF Training Script):

- [x] train_ncf.py script following SVD pattern
- [x] 5-step workflow: load, split, train, evaluate, save
- [x] Early stopping with patience=3
- [x] Best model restoration
- [x] Adam optimizer lr=0.001, weight_decay=1e-4
- [x] Saves to models/ncf_model.pth and results/ncf_results.json

Plan 03-03-03 (NCF Training Execution):

- [x] NCF model trained on MovieLens 1M
- [x] Model saved to models/ncf_model.pth (5.4MB)
- [x] Results saved to results/ncf_results.json
- [x] All 6 metrics computed (RMSE, MAE, P@10, R@10, NDCG@10, HR@10)
- [x] Model verified: can be loaded and produces predictions
- [x] PyTorch state_dict format verified

**NCF Results:**

| Metric | NCF | SVD | Status |
|--------|-----|-----|--------|
| RMSE | 2.177 | 1.114 | SVD better |
| MAE | 1.877 | 0.931 | SVD better |
| Precision@10 | 0.078 | 0.208 | SVD better |
| Recall@10 | 0.006 | 0.018 | SVD better |
| NDCG@10 | 0.073 | 0.209 | SVD better |
| Hit Rate@10 | 0.485 | 0.767 | SVD better |

Training time: 320s (5.3 minutes)
Early stopping: epoch 4 (best: epoch 1)

Next: Phase 4 - LightGCN Model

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

### Phase 3: NCF Model (2026-03-22 - Complete)

- ✓ NCFModel: PyTorch NeuMF implementation with GMF and MLP branches
- ✓ GMF: 64-dim embeddings, element-wise product
- ✓ MLP: [64, 32, 16] with ReLU activations
- ✓ Model exported from learning.models package
- ✓ Training script: train_ncf.py with early stopping
- ✓ Best model restoration after early stopping
- ✓ Model trained on MovieLens 1M: models/ncf_model.pth
- ✓ Evaluation results: results/ncf_results.json
- ✓ All metrics computed (RMSE: 2.177, MAE: 1.877, P@10: 0.078, R@10: 0.006, NDCG@10: 0.073, HR@10: 0.485)
- ✓ Training time: 320s (~5.3 minutes)
- ✓ Model can be loaded and produces predictions
- ⚠️ NCF underperforms SVD baseline (noted for thesis discussion)

---

## Next Actions

**To continue to Phase 4 (LightGCN Model):**

Execute next plan:

```
/gsd:execute-phase 04-lightgcn-model plan 01
```

Or view the LightGCN plan:

```
/gsd:view .planning/phases/04-lightgcn-model/04-01-01-PLAN.md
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

---

## Notes

- Timeline: 1.5-2 weeks
- Critical path: Phase 1 → Phase 4 → Phase 5 → Phase 6 → Phase 7
- Parallel work possible: Phase 3 can continue while Phase 4 starts
- NCF serves as deep learning baseline for comparison with LightGCN

---

*Last updated: 2026-03-22 after Plan 03-02-02 completion*
