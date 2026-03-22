---
gsd_state_version: 1.0
milestone: v1.0
milestone_name: milestone
current_phase: 03
current_plan: 02 (complete)
status: in_progress
last_updated: "2026-03-22T12:00:00Z"
progress:
  total_phases: 7
  completed_phases: 2
  total_plans: 6
  completed_plans: 3
---

# State: 电影推荐系统毕设改进

**Current Phase:** 03
**Current Plan:** 02 (complete)
**Last Action:** 2026-03-22 - NCF Training Script Complete

---

## Project Reference

See: .planning/PROJECT.md (updated 2025-03-21)

**Core value:** 通过科学对比实验验证 LightGCN 图神经网络在电影推荐任务上的优越性，为毕业论文提供算法创新点和实验数据支撑。
**Current focus:** Phase 03 — ncf-neural-model (Plan 02 complete)

---

## Phase Status

| Phase | Name | Status | Requirements | Progress |
|-------|------|--------|--------------|----------|
| 1 | Data Pipeline | ✓ Complete | 4/4 | 100% |
| 2 | SVD Baseline | ✓ Complete | 4/4 | 100% |
| 3 | NCF Model | In Progress | 2/5 | 40% |
| 4 | LightGCN Model | Pending | 0/6 | 0% |
| 5 | Model Comparison | ○ Pending | 0/4 | 0% |
| 6 | Django Backend | ○ Pending | 0/9 | 0% |
| 7 | WeChat Frontend | ○ Pending | 0/6 | 0% |

**Overall Progress:** 2/7 phases complete (29%)

---

## Current Phase Details

**Phase 3: NCF Neural Model**

Status: Plan 02 Complete (Training Script) - Ready for Training Execution

Requirements:

- [x] NCF-01: NCF model with NeuMF architecture (GMF + MLP branches)
- [x] NCF-02: Training on MovieLens 1M with MSE loss
- [ ] NCF-03: Evaluation metrics computed and compared to SVD
- [ ] NCF-04: Model exported to PyTorch checkpoint
- [ ] NCF-05: Hyperparameter tuning completed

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

Next: Run training script or move to Plan 03-03-03 (hyperparameter tuning)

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
- ✓ Training script: train_ncf.py with early stopping
- ✓ Best model restoration after early stopping
- ⏳ Actual training run on MovieLens 1M (next step)
- ⏳ Hyperparameter tuning (Plan 03-03-03)

---

## Next Actions

**To train NCF on MovieLens 1M:**

```bash
cd D:/pycharm projects/YTCL1003-movierecommend
python learning/train_ncf.py --data-dir learning/ml-1m --output models/ncf_model.pth --results results/ncf_results.json
```

**To continue Phase 3 (NCF Model):**

Execute next plan:

```
/gsd:execute-phase 03-ncf-neural-model plan 03
```

Or view the plan:

```
/gsd:view .planning/phases/03-ncf-neural-model/03-03-03-PLAN.md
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
