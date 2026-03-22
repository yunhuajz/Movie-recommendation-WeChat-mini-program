# Phase 1: Data Pipeline - Context

**Gathered:** 2026-03-22
**Status:** Ready for planning

<domain>
## Phase Boundary

Build unified data loading, splitting, and evaluation infrastructure for three recommendation models (SVD, NCF, LightGCN). This phase establishes the data foundation that all subsequent model phases depend on.

**Scope includes:**
- Data loading and preprocessing for MovieLens 1M
- Train/validation/test split with user-level stratification
- User-item interaction graph construction for LightGCN
- Unified evaluation metrics (RMSE, Precision@K, Recall@K, NDCG@K)

**Scope excludes:**
- Model-specific training loops (in respective model phases)
- Model inference code (in API phase)

</domain>

<decisions>
## Implementation Decisions

### Data Split Strategy
- **User-level stratified split** — All ratings from the same user go into the same split
- **Ratio:** 8:1:1 for train:validation:test
- **Rationale:** Prevents data leakage where a user's ratings appear in both train and test
- **Implementation:** Group by UserID first, then split users into train/val/test groups

### Graph Structure (for LightGCN)
- **Format:** PyTorch Geometric Data object
- **Structure:** Bipartite graph with user nodes (0-6039) and item nodes (6040-9918)
- **Edge attributes:** Rating as edge weight, optionally binarized (rating >= 4 = positive)
- **Storage:** In-memory Data object with edge_index (COO format)

### Evaluation Metrics
- **Implementation:** Unified Evaluator class in `learning/evaluator.py`
- **Metrics to implement:**
  - RMSE: Root Mean Square Error for rating prediction
  - Precision@K: Proportion of relevant items in top-K recommendations
  - Recall@K: Proportion of relevant items found in top-K
  - NDCG@K: Normalized Discounted Cumulative Gain for ranking quality
- **K value:** 10 (consistent across all models for comparison)
- **Requirement:** All three models must use the same Evaluator to ensure fair comparison

### Data Loader Design
- **Framework:** PyTorch Dataset/DataLoader
- **Dataset types:**
  - `MovieLensDataset` — General rating data for SVD
  - `NCFDataset` — With negative sampling for NCF
  - `LightGCNDataset` — Graph-based sampling for LightGCN
- **Batch size:** Configurable, default 256 for NCF/LightGCN, 1024 for SVD
- **Device support:** GPU tensors ready (to(device) in DataLoader)

### Negative Sampling (for NCF/LightGCN)
- **Strategy:** Fixed ratio negative sampling
- **Ratio:** 4 negative samples per positive sample
- **Method:** Random sampling from non-interacted items
- **Exclusion:** SVD does not use negative sampling (direct rating prediction)

### Data File Handling
- **Source:** Read from raw `ml-1m/` directory (ratings.dat, movies.dat, users.dat)
- **Preprocessing:** Real-time preprocessing, no dependency on existing `preprocess.p`
- **Caching:** Option to cache processed splits as .pt files for faster loading

### Claude's Discretion
- Exact implementation details of Evaluator class methods
- Specific PyTorch Dataset internal structure
- Graph construction optimization details
- Caching strategy implementation

</decisions>

<specifics>
## Specific Ideas

- "I want the three models to be compared fairly — same data splits, same evaluation code"
- "LightGCN needs the graph structure, but SVD and NCF should share the same underlying data"
- "Negative sampling is important for NCF and LightGCN but not for SVD"

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Dataset Format
- `learning/ml-1m/README` — MovieLens 1M dataset format documentation
- `learning/ml-1m/ratings.dat` — Rating data structure
- `learning/ml-1m/movies.dat` — Movie metadata structure
- `learning/ml-1m/users.dat` — User metadata structure

### Existing Code
- `learning/Final.ipynb` — Current TensorFlow 1.x preprocessing and model code
- `django/mysite/connTest/my_data.py` — Current Django data loading (for reference)

### Requirements
- `.planning/REQUIREMENTS.md` — Phase 1 requirements (DATA-01~04)

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- MovieLens 1M dataset files in `learning/ml-1m/`
- Existing `preprocess.p` shows preprocessing patterns (though we'll rebuild for PyTorch)
- Data loading patterns in `my_data.py` for reference

### Established Patterns
- Data is currently loaded via pickle files in `my_data.py`
- Each function reloads pickle files (inefficient pattern to avoid)
- Movie ID to index mapping required (IDs are not sequential)

### Integration Points
- Data loader will be used by:
  - Phase 2 (SVD) — via surprise library or direct numpy
  - Phase 3 (NCF) — via PyTorch DataLoader
  - Phase 4 (LightGCN) — via PyG Data object
- Evaluator will be imported by all three model training scripts

### Technical Notes
- Current pickle file `preprocess.p` is 120MB — loading it each request is slow
- Movie IDs in dataset don't match row indices (need mapping dictionary)
- Ratings range from 1-5 (explicit feedback)

</code_context>

<deferred>
## Deferred Ideas

- Real-time data streaming (not needed for static dataset)
- Data augmentation techniques (out of scope for this phase)
- Multi-threaded data loading (can be added later if needed)

</deferred>

---

*Phase: 01-data-pipeline*
*Context gathered: 2026-03-22*
