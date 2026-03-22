# Phase 1: Data Pipeline - Research

**Researched:** 2026-03-22
**Domain:** PyTorch Recommendation Systems, Graph Neural Networks
**Confidence:** HIGH

## Summary

This phase establishes the data foundation for comparing three recommendation models (SVD, NCF, LightGCN) on MovieLens 1M dataset. The key challenge is designing a unified data infrastructure that serves all three models while respecting their different requirements: SVD needs explicit rating data, NCF requires negative sampling for implicit feedback, and LightGCN operates on a bipartite graph structure.

User-level stratified splitting is critical to prevent data leakage - if a user's ratings appear in both train and test sets, the model can memorize user preferences rather than learning generalizable patterns. This is especially important for LightGCN's graph-based approach where user nodes must be completely separated.

**Primary recommendation:** Implement three Dataset classes sharing a common data loading core, with a unified Evaluator class ensuring fair comparison across all models.

## User Constraints (from CONTEXT.md)

### Locked Decisions
- **Data Split Strategy:** User-level stratified split with 8:1:1 ratio (train:val:test)
- **Graph Structure:** PyTorch Geometric Data object with bipartite graph (user nodes 0-6039, item nodes 6040-9918)
- **Evaluation Metrics:** RMSE, Precision@K, Recall@K, NDCG@K (K=10)
- **Negative Sampling:** Fixed ratio 4:1 (4 negatives per positive) for NCF/LightGCN
- **Data Source:** Real-time preprocessing from raw ml-1m/ files, no dependency on existing preprocess.p

### Claude's Discretion
- Exact Evaluator class method implementations
- Specific PyTorch Dataset internal structures
- Graph construction optimization details
- Caching strategy implementation

### Deferred Ideas (OUT OF SCOPE)
- Real-time data streaming
- Data augmentation techniques
- Multi-threaded data loading

## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| DATA-01 | 统一数据加载器支持 MovieLens 1M 数据集读取 | PyTorch Dataset API, pandas read_table with '::' separator |
| DATA-02 | 用户分层划分训练集/验证集/测试集（8:1:1） | sklearn GroupShuffleSplit or manual user grouping |
| DATA-03 | 构建用户-电影交互二分图（为 LightGCN 准备） | PyTorch Geometric Data with COO edge_index format |
| DATA-04 | 实现统一的评估指标计算工具 | RMSE (sklearn), Ranking metrics (custom or torchmetrics) |

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| PyTorch | 2.0+ | Deep learning framework | Industry standard for recommendation research |
| PyTorch Geometric | 2.3+ | Graph neural networks | Official library for GNNs, supports LightGCN patterns |
| pandas | 2.0+ | Data loading and preprocessing | Handles MovieLens '::' delimiter natively |
| scikit-learn | 1.3+ | Train/test splitting utilities | GroupShuffleSplit for user-level stratification |
| numpy | 1.24+ | Numerical operations | Foundation for all numeric operations |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| torchmetrics | 1.0+ | Evaluation metrics | Pre-built RMSE, Precision, Recall implementations |
| scipy | 1.10+ | Sparse matrix operations | Graph adjacency sparse representations |
| tqdm | 4.65+ | Progress bars | Data loading feedback for large datasets |

**Installation:**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install torch-geometric torch-scatter torch-sparse -f https://data.pyg.org/whl/torch-2.0.0+cu118.html
pip install pandas scikit-learn numpy torchmetrics scipy tqdm
```

**Version verification:**
```bash
python -c "import torch; print(torch.__version__)"  # Expected: 2.0.0+
python -c "import torch_geometric; print(torch_geometric.__version__)"  # Expected: 2.3.0+
```

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| PyTorch Geometric | DGL (Deep Graph Library) | DGL has more graph ops but PyG is lighter, better documented for LightGCN |
| scikit-learn split | Manual numpy split | sklearn provides GroupShuffleSplit which handles user stratification natively |
| torchmetrics | Manual implementation | torchmetrics has optimized GPU implementations and handles edge cases |

## Architecture Patterns

### Recommended Project Structure
```
learning/
├── data/
│   ├── __init__.py
│   ├── dataset.py          # Base MovieLensDataset class
│   ├── ncf_dataset.py      # NCFDataset with negative sampling
│   ├── lightgcn_dataset.py # LightGCNDataset with graph structure
│   └── splitter.py         # User-level stratified split logic
├── graph/
│   ├── __init__.py
│   └── builder.py          # PyTorch Geometric graph construction
├── evaluation/
│   ├── __init__.py
│   └── evaluator.py        # Unified Evaluator class
└── utils/
    ├── __init__.py
    └── constants.py        # Dataset paths, column names, etc.
```

### Pattern 1: Shared Data Loading Core
**What:** A base data loading class that reads and preprocesses MovieLens files, shared by all three Dataset types.
**When to use:** When multiple models need the same raw data but different input formats.
**Example:**
```python
# Source: MovieLens 1M README + PyTorch Dataset docs
class MovieLensDataLoader:
    """Shared data loading logic for all models."""

    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        self.users_df = None
        self.movies_df = None
        self.ratings_df = None
        self._load_data()

    def _load_data(self):
        # MovieLens uses '::' delimiter
        self.users = pd.read_table(
            f"{self.data_dir}/users.dat",
            sep='::', header=None, engine='python',
            names=['UserID', 'Gender', 'Age', 'Occupation', 'Zip-code']
        )
        self.movies = pd.read_table(
            f"{self.data_dir}/movies.dat",
            sep='::', header=None, engine='python',
            names=['MovieID', 'Title', 'Genres']
        )
        self.ratings = pd.read_table(
            f"{self.data_dir}/ratings.dat",
            sep='::', header=None, engine='python',
            names=['UserID', 'MovieID', 'Rating', 'Timestamp']
        )
```

### Pattern 2: User-Level Stratified Split
**What:** Group by UserID first, then split the user groups into train/val/test.
**When to use:** When preventing data leakage is critical - same user's ratings must stay in one split.
**Example:**
```python
# Source: sklearn GroupShuffleSplit documentation
from sklearn.model_selection import GroupShuffleSplit

def user_level_split(ratings_df, train_ratio=0.8, val_ratio=0.1, test_ratio=0.1, random_state=42):
    """Split users first, then collect all their ratings."""
    unique_users = ratings_df['UserID'].unique()
    n_users = len(unique_users)

    # First split: separate test
    test_size = test_ratio
    train_val_size = 1 - test_size

    gss = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=random_state)
    train_val_idx, test_idx = next(gss.split(ratings_df, groups=ratings_df['UserID']))

    train_val_df = ratings_df.iloc[train_val_idx]
    test_df = ratings_df.iloc[test_idx]

    # Second split: separate train and val from remaining
    val_size = val_ratio / (train_ratio + val_ratio)
    gss2 = GroupShuffleSplit(n_splits=1, test_size=val_size, random_state=random_state)
    train_idx, val_idx = next(gss2.split(train_val_df, groups=train_val_df['UserID']))

    train_df = train_val_df.iloc[train_idx]
    val_df = train_val_df.iloc[val_idx]

    return train_df, val_df, test_df
```

### Pattern 3: PyTorch Geometric Bipartite Graph
**What:** Construct a bipartite user-item graph using edge_index in COO format.
**When to use:** LightGCN and other graph-based recommenders.
**Example:**
```python
# Source: PyTorch Geometric Data documentation + LightGCN paper
from torch_geometric.data import Data

def build_bipartite_graph(ratings_df, num_users=6040, num_items=3706):
    """Build user-item bipartite graph for LightGCN.

    Node IDs: users [0, num_users-1], items [num_users, num_users+num_items-1]
    """
    # Remap movie IDs to contiguous indices
    unique_movies = ratings_df['MovieID'].unique()
    movie_id_map = {mid: i for i, mid in enumerate(unique_movies)}

    # Create edges: user -> item
    edge_list = []
    for _, row in ratings_df.iterrows():
        user_node = int(row['UserID']) - 1  # UserID starts at 1
        item_node = num_users + movie_id_map[int(row['MovieID'])]
        edge_list.append([user_node, item_node])
        edge_list.append([item_node, user_node])  # Undirected

    edge_index = torch.tensor(edge_list, dtype=torch.long).t().contiguous()

    # Optional: edge weights from ratings
    edge_attr = torch.tensor(ratings_df['Rating'].values, dtype=torch.float)

    data = Data(edge_index=edge_index, edge_attr=edge_attr,
                num_nodes=num_users + num_items)
    return data
```

### Pattern 4: Negative Sampling for Implicit Feedback
**What:** Sample non-interacted items as negative examples for each positive interaction.
**When to use:** NCF and LightGCN training (not SVD which uses explicit ratings).
**Example:**
```python
# Source: NCF paper implementation patterns
class NCFDataset(Dataset):
    """Dataset with 4:1 negative sampling."""

    def __init__(self, ratings_df, num_negatives=4):
        self.positives = ratings_df[ratings_df['Rating'] >= 4]  # Implicit feedback threshold
        self.num_users = ratings_df['UserID'].max()
        self.num_items = ratings_df['MovieID'].max()
        self.num_negatives = num_negatives

        # Build user-item interaction dict for fast lookup
        self.user_items = ratings_df.groupby('UserID')['MovieID'].apply(set).to_dict()

    def __getitem__(self, idx):
        row = self.positives.iloc[idx % len(self.positives)]
        user = int(row['UserID'])
        pos_item = int(row['MovieID'])

        # Sample negatives
        negatives = []
        while len(negatives) < self.num_negatives:
            neg = random.randint(1, self.num_items)
            if neg not in self.user_items.get(user, set()):
                negatives.append(neg)

        return {
            'user': torch.tensor(user),
            'pos_item': torch.tensor(pos_item),
            'neg_items': torch.tensor(negatives)
        }
```

### Anti-Patterns to Avoid
- **Anti-pattern: Random split without grouping:** Splitting individual ratings rather than users causes data leakage - the model will see the same user in train and test.
- **Anti-pattern: In-place data modification:** Mutating DataFrames during preprocessing makes debugging impossible and creates subtle bugs.
- **Anti-pattern: Lazy loading in __getitem__:** Loading from disk in __getitem__ creates massive I/O overhead; preload in __init__.
- **Anti-pattern: Global state for splits:** Storing splits as module-level variables makes testing impossible and causes state pollution.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Train/test split | Manual numpy slicing | sklearn GroupShuffleSplit | Handles user stratification, reproducible seeds, multiple splits |
| RMSE calculation | Manual ((pred - true) ** 2).mean() | sklearn.metrics.mean_squared_error | Handles edge cases, squared parameter, efficient implementation |
| Graph construction | Manual adjacency matrix | PyTorch Geometric Data | COO format is memory efficient, handles sparse operations |
| Progress bars | Print every N iterations | tqdm | Auto rate estimation, clean output, context manager support |
| Metric aggregation | Manual list averaging | torchmetrics.Metric | GPU support, distributed training ready, proper accumulation |

**Key insight:** Custom split implementations are a common source of data leakage bugs. sklearn's GroupShuffleSplit has been battle-tested across thousands of projects and handles edge cases like users with few ratings.

## Common Pitfalls

### Pitfall 1: Data Leakage Through User Overlap
**What goes wrong:** Test set contains ratings from users who also appear in training set, giving the model unfair advantage.
**Why it happens:** Default train_test_split treats each rating as independent sample.
**How to avoid:** Always group by UserID before splitting.
**Warning signs:** Model achieves unrealistically high accuracy on validation set.

### Pitfall 2: Movie ID to Index Mapping Errors
**What goes wrong:** Movie IDs in MovieLens are not contiguous (1-3952 with gaps), but models expect 0-indexed contiguous indices.
**Why it happens:** Directly using MovieID as embedding index causes out-of-bounds or wrong embeddings.
**How to avoid:** Create explicit movie_id -> index mapping dictionary.
**Warning signs:** IndexError in embedding lookup or unexpected recommendation results.

### Pitfall 3: Bipartite Graph Node ID Collision
**What goes wrong:** User node 5 and item node 5 are the same index in a flat graph structure.
**Why it happens:** Not offsetting item node IDs by num_users causes edges to point to wrong nodes.
**How to avoid:** Item nodes start at num_users (e.g., users 0-6039, items 6040-9918).
**Warning signs:** Graph has unexpected connectivity patterns, training loss doesn't decrease.

### Pitfall 4: Negative Sampling Performance
**What goes wrong:** O(n) lookup for each negative sample makes DataLoader extremely slow.
**Why it happens:** Checking if item is in user's interaction list via list scanning.
**How to avoid:** Pre-build user->items dict with set values for O(1) lookup.
**Warning signs:** DataLoader becomes bottleneck, GPU utilization low.

### Pitfall 5: Rating Scale Inconsistency
**What goes wrong:** Different models expect different rating scales (0-1 vs 1-5).
**Why it happens:** NCF typically uses binary labels (0/1) while SVD uses actual ratings.
**How to avoid:** Document expected ranges in Dataset docstrings, provide normalization utilities.
**Warning signs:** Model converges to predicting mean, RMSE unexpectedly high.

## Code Examples

### Complete Evaluator Implementation
```python
# Source: Custom implementation based on recommendation system best practices
import torch
import torch.nn.functional as F
from sklearn.metrics import mean_squared_error
from typing import Dict, List

class Evaluator:
    """Unified evaluation for SVD, NCF, and LightGCN.

    Supports:
    - RMSE: For rating prediction tasks (SVD)
    - Precision@K, Recall@K, NDCG@K: For ranking tasks (NCF, LightGCN)
    """

    def __init__(self, k: int = 10):
        self.k = k

    def rmse(self, y_true: torch.Tensor, y_pred: torch.Tensor) -> float:
        """Root Mean Square Error for rating prediction."""
        return torch.sqrt(F.mse_loss(y_pred, y_true)).item()

    def precision_at_k(self, recommendations: torch.Tensor,
                       ground_truth: torch.Tensor) -> float:
        """Precision@K: relevant items in top-K / K"""
        hits = (recommendations.unsqueeze(1) == ground_truth).float()
        return hits.sum().item() / (len(recommendations) * self.k)

    def recall_at_k(self, recommendations: torch.Tensor,
                    ground_truth: torch.Tensor) -> float:
        """Recall@K: relevant items found / total relevant items"""
        hits = (recommendations.unsqueeze(1) == ground_truth).float()
        return hits.sum().item() / len(ground_truth)

    def ndcg_at_k(self, recommendations: torch.Tensor,
                  ground_truth: torch.Tensor) -> float:
        """NDCG@K: Normalized Discounted Cumulative Gain."""
        # DCG = sum(rel_i / log2(i+2))
        # IDCG = ideal DCG (all relevant at top)
        hits = (recommendations.unsqueeze(1) == ground_truth).any(dim=1).float()
        positions = torch.arange(1, self.k + 1, dtype=torch.float)
        dcg = (hits / torch.log2(positions + 1)).sum()

        # IDCG assumes all relevant items at top positions
        num_relevant = len(ground_truth)
        ideal_hits = torch.ones(min(num_relevant, self.k))
        ideal_positions = torch.arange(1, len(ideal_hits) + 1, dtype=torch.float)
        idcg = (ideal_hits / torch.log2(ideal_positions + 1)).sum()

        return (dcg / idcg).item() if idcg > 0 else 0.0

    def evaluate_batch(self, predictions: Dict[str, torch.Tensor]) -> Dict[str, float]:
        """Evaluate a batch of predictions."""
        results = {}
        if 'ratings' in predictions:
            results['rmse'] = self.rmse(predictions['ratings'], predictions['pred_ratings'])
        if 'recommendations' in predictions:
            results['precision@k'] = self.precision_at_k(
                predictions['recommendations'], predictions['ground_truth']
            )
            results['recall@k'] = self.recall_at_k(
                predictions['recommendations'], predictions['ground_truth']
            )
            results['ndcg@k'] = self.ndcg_at_k(
                predictions['recommendations'], predictions['ground_truth']
            )
        return results
```

### Dataset Factory Pattern
```python
# Source: PyTorch Dataset best practices
from typing import Type

def get_dataset(model_type: str, data_dir: str, split: str = 'train') -> Dataset:
    """Factory function to get appropriate Dataset for model type.

    Args:
        model_type: 'svd', 'ncf', or 'lightgcn'
        data_dir: Path to ml-1m dataset
        split: 'train', 'val', or 'test'
    """
    dataset_map = {
        'svd': MovieLensDataset,
        'ncf': NCFDataset,
        'lightgcn': LightGCNDataset
    }

    if model_type not in dataset_map:
        raise ValueError(f"Unknown model type: {model_type}")

    return dataset_map[model_type](data_dir, split)
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| MovieLens 20M | MovieLens 1M for research | Always | 1M is standard for academic papers, faster experimentation |
| Random negative sampling | Hard negative mining | 2020+ | Better model performance but adds complexity |
| Leave-one-out evaluation | Full ranking evaluation | 2019+ | More realistic but computationally expensive |
| PyTorch sparse tensors | PyTorch Geometric | 2021+ | Better GNN support, optimized sparse ops |

**Deprecated/outdated:**
- TensorFlow 1.x (current project uses this): EOL, no longer maintained
- Python pickle for model storage: Not secure, use torch.save instead

## Open Questions

1. **Graph normalization for LightGCN**
   - What we know: LightGCN uses symmetric normalization (D^-0.5 * A * D^-0.5)
   - What's unclear: Should normalization be pre-computed or done during message passing
   - Recommendation: Pre-compute normalized adjacency for efficiency

2. **Cold start users in evaluation**
   - What we know: Users in test set need at least one interaction
   - What's unclear: How to handle new users not in training graph
   - Recommendation: Filter test set to users present in training

## Validation Architecture

> Skip this section entirely if workflow.nyquist_validation is explicitly set to false in .planning/config.json. If the key is absent, treat as enabled.

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest 7.0+ |
| Config file | pyproject.toml or pytest.ini (see Wave 0) |
| Quick run command | `pytest tests/test_data*.py -x -v` |
| Full suite command | `pytest tests/ -v --tb=short` |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| DATA-01 | DataLoader correctly parses MovieLens 1M format | unit | `pytest tests/test_dataset.py::test_load_movielens -x` | ❌ Wave 0 |
| DATA-02 | User-level split prevents data leakage | integration | `pytest tests/test_splitter.py::test_no_user_overlap -x` | ❌ Wave 0 |
| DATA-03 | Bipartite graph has correct node count | unit | `pytest tests/test_graph.py::test_graph_structure -x` | ❌ Wave 0 |
| DATA-04 | Evaluator computes correct metrics | unit | `pytest tests/test_evaluator.py::test_metrics -x` | ❌ Wave 0 |

### Sampling Rate
- **Per task commit:** `pytest tests/test_data*.py -x`
- **Per wave merge:** `pytest tests/test_data*.py -v --tb=short`
- **Phase gate:** All tests pass before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `tests/test_dataset.py` - covers DATA-01
- [ ] `tests/test_splitter.py` - covers DATA-02
- [ ] `tests/test_graph.py` - covers DATA-03
- [ ] `tests/test_evaluator.py` - covers DATA-04
- [ ] `tests/conftest.py` - shared fixtures (data paths, sample data)
- [ ] Framework install: `pip install pytest pytest-cov` - if none detected

## Sources

### Primary (HIGH confidence)
- MovieLens 1M README (`learning/ml-1m/README`) - Dataset format specification
- PyTorch Dataset documentation - https://pytorch.org/docs/stable/data.html
- PyTorch Geometric Data documentation - https://pytorch-geometric.readthedocs.io/

### Secondary (MEDIUM confidence)
- LightGCN paper (He et al., 2020) - Graph construction patterns
- NCF paper (He et al., 2017) - Negative sampling strategy
- sklearn GroupShuffleSplit documentation - User stratification implementation

### Tertiary (LOW confidence)
- Current project code (`learning/Final.ipynb`, `django/mysite/connTest/my_data.py`) - Reference patterns only, not best practices

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - Based on official PyTorch/PyG documentation
- Architecture: HIGH - Follows established recommendation system patterns
- Pitfalls: HIGH - Common issues well-documented in literature

**Research date:** 2026-03-22
**Valid until:** 2026-06-22 (PyTorch ecosystem is stable)

---

*Research complete. Planner can now create PLAN.md files.*
