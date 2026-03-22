# Phase 4: LightGCN Model - Context

**Gathered:** 2026-03-22
**Status:** Ready for planning

<domain>
## Phase Boundary

Implement LightGCN graph neural network model as the core innovation of the thesis. LightGCN is a 2020 SIGIR paper that simplifies GCN for recommendation by removing feature transformation and nonlinear activation.

**Scope includes:**
- LightGCN graph convolution layers (without activation, with symmetric normalization)
- Layer aggregation (weighted sum)
- Training on MovieLens 1M with MSE loss for rating prediction
- Evaluation using unified metrics (RMSE, Precision@K, Recall@K, NDCG@K)
- Model export to .pth format

**Scope excludes:**
- Graph construction (done in Phase 1 via `graph_builder.py`)
- BPR loss (using MSE for explicit feedback alignment with SVD/NCF)
- Negative sampling (not needed for explicit rating prediction)

**Key constraint:** Must achieve best metrics among all three models (SVD, NCF, LightGCN) to justify as thesis innovation point.

</domain>

<decisions>
## Implementation Decisions

### Architecture — Layers & Embedding Dimensions

**Number of layers:** 3 layers
- Rationale: Original paper recommends 3 layers for MovieLens, captures 3-hop neighbors without over-smoothing

**Embedding dimension:** 64
- Rationale: Consistent with NCF for fair capacity comparison

**Layer aggregation:** Weighted sum with equal weights (1/3 each layer)
- Rationale: Follows LightGCN paper's approach of simple average across layers
- Formula: `e_u = (e_u^(0) + e_u^(1) + e_u^(2)) / 3`

### Training Configuration

**Learning rate:** 0.001
- Rationale: Adam default, aligned with NCF training

**Epochs:** 200 (with early stopping)
- Rationale: Graph propagation needs more iterations than SVD's 20 epochs

**Optimizer:** Adam
- Rationale: Standard optimizer, consistent across all three models

**Early stopping:**
- Patience: 20 epochs
- Monitor: Validation RMSE
- Rationale: Aligns with optimization objective (minimize RMSE)

### Loss Function

**Choice:** MSE (Mean Squared Error)
- Rationale:
  1. Dataset has explicit ratings (1-5), same as SVD
  2. Fair comparison requires same optimization target across all models
  3. Original paper's BPR is for implicit feedback only

**Prediction output:**
- Use inner product of user and item embeddings
- Map to [1, 5] range via: `pred = 1 + 4 * sigmoid(u · i)`
- Alternative: Direct inner product with clamp to [1, 5]

**Negative sampling:** Not used
- Rationale: Explicit rating prediction uses all (user, item, rating) triples from training set
- No need to construct negative pairs for MSE loss

### Normalization Strategy

**Symmetric normalization:** D^-0.5 * A * D^-0.5
- Rationale: LightGCN paper's core propagation rule

**Self-loops:** Not added
- Rationale: LightGCN naturally includes self-information through multi-layer propagation

**Edge weights:** Binarized (rating > 0 → 1)
- Rationale:
  1. Graph propagation only needs interaction existence
  2. Keeps alignment with SVD/NCF on "interaction" information
  3. Final prediction still outputs continuous rating via embedding dot product

### Claude's Discretion
- Exact implementation of graph convolution (matrix multiplication vs sparse operations)
- Device placement (CPU vs GPU tensor handling)
- Batch size for training loop
- Model checkpointing frequency during training
- Inference optimization (pre-compute all user/item embeddings)

</decisions>

<specifics>
## Specific Ideas

- "LightGCN should outperform both SVD and NCF — this is the thesis innovation point"
- "Use the same embedding dimension (64) as NCF for fair capacity comparison"
- "MSE loss aligns with SVD's rating prediction, even though LightGCN paper uses BPR for implicit feedback"
- "Binarized edges for graph structure, but continuous output for rating prediction"
- "3 layers captures enough collaborative signal without over-smoothing on MovieLens 1M"

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### LightGCN Paper
- Original paper: "LightGCN: Simplifying and Powering Graph Convolution Network for Recommendation" (SIGIR 2020)
- Key concepts: Remove transformation and activation, only keep neighborhood aggregation

### Existing Code
- `learning/graph_builder.py` — Bipartite graph construction for LightGCN (Phase 1)
- `learning/data/dataset.py` — `LightGCNDataset` class with graph access
- `learning/evaluator.py` — Unified evaluation metrics
- `learning/models/svd_model.py` — Reference model interface pattern
- `learning/utils/constants.py` — DEFAULT_EMBEDDING_DIM=64, DEFAULT_K=10

### Requirements
- `.planning/REQUIREMENTS.md` — LIGHT-01~06 requirements

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `graph_builder.build_bipartite_graph()` — Creates PyG Data object with edge_index
- `LightGCNDataset` — Provides graph access + user-item interaction mapping
- `Evaluator` — RMSE, Precision@K, Recall@K, NDCG@K, HitRate@K
- Constants: NUM_USERS=6040, DEFAULT_EMBEDDING_DIM=64, DEFAULT_K=10

### Established Patterns
- Node mapping: Users 0-6039, Items 6040-9918 (offset by num_users)
- Dataset split: User-level 8:1:1 via `user_level_split()`
- Model interface: `fit()`, `predict()`, `evaluate_rating()`, `evaluate_ranking()`, `save()`, `load()`
- Training script pattern: `train_{model}.py` with argparse, timing, results JSON

### Integration Points
- Input: `LightGCNDataset` provides graph via `get_graph()` and training samples
- Output: Model saves to `models/lightgcn_model.pth`, results to `results/lightgcn_results.json`
- Evaluation: Use same `Evaluator(k=10)` as SVD for fair comparison

### Technical Notes
- PyTorch Geometric may be needed for efficient graph operations
- Graph has ~2M edges (1M ratings × 2 for undirected)
- Embedding matrix size: (9746, 64) = ~2.5MB (users + items)
- LightGCN propagation can be pre-computed: final embeddings = f(initial_embeddings, graph)

</code_context>

<deferred>
## Deferred Ideas

- BPR loss variant (for implicit feedback scenario — not needed for this explicit rating task)
- Attention-based layer aggregation (LightGCN paper shows simple average works best)
- Self-supervised learning augmentation (NGCF/LightGCN extensions — out of scope)
- Multi-scale graph coarsening (too complex for thesis scope)

</deferred>

---

*Phase: 04-lightgcn-model*
*Context gathered: 2026-03-22*
