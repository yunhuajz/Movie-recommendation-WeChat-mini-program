---
phase: 04-lightgcn-model
plan: 01
type: execute
wave: 1
depends_on: []
files_modified:
  - learning/models/lightgcn_model.py
  - learning/train_lightgcn.py
  - learning/models/__init__.py
autonomous: true
requirements:
  - LIGHT-01
  - LIGHT-02
  - LIGHT-03
  - LIGHT-04
  - LIGHT-05
  - LIGHT-06
must_haves:
  truths:
    - "LightGCN model implements 3 graph convolution layers with symmetric normalization"
    - "Layer aggregation uses weighted sum with equal weights (1/3 each)"
    - "Model trains on MovieLens 1M with MSE loss and achieves RMSE < 1.0"
    - "Evaluation computes all 6 metrics (RMSE, MAE, P@10, R@10, NDCG@10, HR@10)"
    - "Model exports to .pth format and can be loaded for inference"
    - "LightGCN metrics outperform SVD baseline (RMSE 1.11, P@10 0.21)"
  artifacts:
    - path: "learning/models/lightgcn_model.py"
      provides: "LightGCN model with graph convolution, layer aggregation, training loop"
      min_lines: 250
    - path: "learning/train_lightgcn.py"
      provides: "Training script with argparse, early stopping, results export"
      min_lines: 120
    - path: "models/lightgcn_model.pth"
      provides: "Trained model checkpoint"
    - path: "results/lightgcn_results.json"
      provides: "Evaluation metrics and training configuration"
  key_links:
    - from: "lightgcn_model.py"
      to: "graph_builder.py"
      via: "LightGCNDataset.get_graph()"
      pattern: "build_bipartite_graph|edge_index"
    - from: "lightgcn_model.py"
      to: "evaluator.py"
      via: "evaluate_rating() and evaluate_ranking() methods"
      pattern: "Evaluator\\(k=10\\)"
    - from: "train_lightgcn.py"
      to: "lightgcn_model.py"
      via: "from learning.models.lightgcn_model import LightGCN"
      pattern: "from learning.models.lightgcn_model import LightGCN"
---

<objective>
Implement LightGCN graph neural network model as the core innovation of the thesis. LightGCN simplifies GCN for recommendation by removing feature transformation and nonlinear activation, using only neighborhood aggregation with symmetric normalization.

Purpose: Provide a state-of-the-art graph-based recommendation model that should outperform SVD and NCF baselines, justifying the thesis contribution.
Output: Trained LightGCN model with exported checkpoint and evaluation results.
</objective>

<execution_context>
@C:/Users/24841/.claude/get-shit-done/workflows/execute-plan.md
@C:/Users/24841/.claude/get-shit-done/templates/summary.md
</execution_context>

<context>
@.planning/ROADMAP.md
@.planning/REQUIREMENTS.md
@.planning/phases/04-lightgcn-model/04-CONTEXT.md

@learning/models/svd_model.py
@learning/graph_builder.py
@learning/data/dataset.py
@learning/evaluator.py
@learning/train_svd.py
@learning/utils/constants.py

## Key Implementation Details

### LightGCN Architecture (from 04-CONTEXT.md)
- **3 graph convolution layers** - captures 3-hop neighbors without over-smoothing
- **64-dimensional embeddings** - consistent with NCF for fair capacity comparison
- **Weighted sum aggregation** - equal weights (1/3 each layer): e_u = (e_u^(0) + e_u^(1) + e_u^(2)) / 3
- **Symmetric normalization** - D^-0.5 * A * D^-0.5 (LightGCN core)
- **No self-loops** - LightGCN naturally includes self-info through multi-layer propagation
- **Binarized edges** - rating > 0 becomes edge weight 1

### Training Configuration
- **Learning rate:** 0.001
- **Epochs:** 200 (with early stopping, patience=20)
- **Optimizer:** Adam
- **Loss:** MSE (for explicit rating prediction, aligned with SVD)
- **Early stopping:** Monitor validation RMSE

### Prediction Formula
```python
pred = 1 + 4 * sigmoid(user_emb · item_emb)  # Maps to [1, 5] rating range
```

### Node Mapping (from graph_builder.py)
- Users: 0 to 6039 (6040 users)
- Items: 6040 to 9918 (3706 items, offset by num_users)
- Total nodes: 9746

### Graph Access (from LightGCNDataset)
```python
from learning.data.dataset import LightGCNDataset
dataset = LightGCNDataset(data_dir, ratings_df)
graph = dataset.get_graph()  # PyG Data with edge_index
```

### Model Interface Pattern (from svd_model.py)
```python
class LightGCN:
    def __init__(self, num_users, num_items, embedding_dim=64, n_layers=3, ...)
    def fit(self, train_dataset, val_dataset=None) -> 'LightGCN'
    def predict_rating(self, user_id, movie_id) -> float
    def predict_batch(self, user_ids, movie_ids) -> torch.Tensor
    def evaluate_rating(self, test_df, evaluator) -> Dict[str, float]
    def evaluate_ranking(self, test_df, evaluator, k=10) -> Dict[str, float]
    def save(self, path)
    @classmethod
    def load(cls, path) -> 'LightGCN'
```

### Training Script Pattern (from train_svd.py)
```python
# 1. Load data with MovieLensDataLoader
# 2. Split with user_level_split
# 3. Create LightGCNDataset for graph access
# 4. Train with early stopping on val RMSE
# 5. Evaluate rating and ranking metrics
# 6. Save model to .pth and results to JSON
```

### Constants (from constants.py)
- NUM_USERS = 6040
- DEFAULT_EMBEDDING_DIM = 64
- DEFAULT_K = 10
- MIN_RATING = 1, MAX_RATING = 5
</context>

<tasks>

<task type="auto" tdd="true">
  <name>Task 1: Implement LightGCN model class</name>
  <files>learning/models/lightgcn_model.py</files>
  <read_first>
    - learning/models/svd_model.py (reference interface pattern)
    - learning/graph_builder.py (graph structure and node mapping)
    - learning/utils/constants.py (NUM_USERS, DEFAULT_EMBEDDING_DIM)
    - learning/evaluator.py (evaluation interface)
  </read_first>
  <behavior>
    - Test 1: Model initializes with correct dimensions (num_users=6040, num_items=3706, embedding_dim=64, n_layers=3)
    - Test 2: Initial embeddings are learnable parameters with shape (9746, 64) for 3-layer model
    - Test 3: forward() computes symmetric normalized adjacency correctly
    - Test 4: propagate() applies 3 graph convolution layers and returns list of embeddings per layer
    - Test 5: get_final_embeddings() aggregates 3 layers with equal weights (1/3 each)
    - Test 6: predict_rating() returns value in [1.0, 5.0] range using sigmoid mapping
    - Test 7: Model can be saved and loaded preserving all parameters
  </behavior>
  <action>
Create `learning/models/lightgcn_model.py` implementing the LightGCN model:

**Class definition:**
```python
class LightGCN(nn.Module):
    def __init__(self, num_users: int, num_items: int, embedding_dim: int = 64,
                 n_layers: int = 3, node_dropout: float = 0.0,
                 message_dropout: float = 0.0):
        """LightGCN model for recommendation.

        Args:
            num_users: Number of users (6040 for MovieLens 1M)
            num_items: Number of items (3706 for MovieLens 1M)
            embedding_dim: Embedding dimension (default: 64)
            n_layers: Number of graph convolution layers (default: 3)
            node_dropout: Node dropout rate (default: 0.0)
            message_dropout: Message dropout rate (default: 0.0)
        """
```

**Key methods to implement:**

1. **__init__**: Initialize embedding matrix E of shape (num_users + num_items, embedding_dim) with Xavier uniform initialization

2. **_compute_norm**: Compute symmetric normalization degree matrix D^-0.5 for each node
   - Formula: norm[i] = 1 / sqrt(degree(i) + 1e-10)
   - Degrees computed from edge_index (count occurrences of each node)

3. **forward**: Full propagation returning final embeddings
   - Input: edge_index (2, num_edges) tensor
   - Steps:
     a. Compute normalization coefficients
     b. For layer in range(n_layers): apply graph convolution
     c. Aggregate all layer embeddings with equal weights (1/(n_layers+1) for layer 0, 1/(n_layers+1) for each propagation layer)
   - Return: final user embeddings, final item embeddings

4. **propagate**: Single graph convolution layer
   - Formula: E^(k+1) = D^-0.5 * A * D^-0.5 * E^(k)
   - Where A is adjacency (edge_index), D is degree matrix
   - Implementation: message passing with symmetric normalization

5. **get_final_embeddings**: Aggregate embeddings from all layers
   - Formula: E_final = sum(E^(l) for l in 0..n_layers) / (n_layers + 1)

6. **predict_rating**: Predict rating for (user_id, movie_id) pair
   - Get user embedding: user_emb = final_user_embeddings[user_id]
   - Get item embedding: item_emb = final_item_embeddings[movie_id]
   - Compute dot product: score = dot(user_emb, item_emb)
   - Map to [1, 5]: rating = 1 + 4 * sigmoid(score)
   - Return: float rating in [1.0, 5.0]

7. **predict_batch**: Batch prediction for multiple (user, item) pairs
   - Input: user_ids (list of int), movie_ids (list of int)
   - Return: torch.Tensor of shape (batch_size,) with predicted ratings

8. **fit**: Training loop with early stopping
   - Input: train_dataset (LightGCNDataset), val_dataset (optional)
   - Steps:
     a. Initialize optimizer: Adam with lr=0.001
     b. For epoch in 1..200:
        - Get graph: graph = train_dataset.get_graph()
        - Get edge_index from graph
        - Compute MSE loss on training ratings
        - Backward pass and optimizer step
        - Evaluate on validation set if provided
        - Check early stopping: patience=20, monitor val RMSE
     c. Return self

9. **evaluate_rating**: Compute RMSE and MAE on test set
   - Similar to svd_model.py evaluate_rating pattern
   - Use predict_rating for each (user, movie) pair in test_df
   - Return: {'rmse': float, 'mae': float}

10. **evaluate_ranking**: Compute P@10, R@10, NDCG@10, HR@10
    - Similar to svd_model.py evaluate_ranking pattern
    - For each user in test_df:
      - Get all items as candidate pool
      - Predict ratings for all items
      - Get top-k recommendations
      - Compare to ground truth
    - Return: {precision@10, recall@10, ndcg@10, hit_rate@10}

11. **save**: Save model state dict to .pth file
    - Use torch.save() to save model.state_dict()

12. **load**: Load model from .pth file
    - Use torch.load() and model.load_state_dict()

**Symmetric normalization implementation:**
```python
def _compute_norm(self, edge_index, num_nodes):
    """Compute D^-0.5 for symmetric normalization."""
    # Count degrees
    row, col = edge_index
    deg = torch.zeros(num_nodes, device=edge_index.device)
    deg.index_add_(0, row, torch.ones_like(row, dtype=torch.float))
    deg.index_add_(0, col, torch.ones_like(col, dtype=torch.float))

    # D^-0.5
    deg_inv_sqrt = torch.pow(deg + 1e-10, -0.5)
    return deg_inv_sqrt
```

**Graph convolution implementation:**
```python
def propagate(self, x, edge_index, norm):
    """Single LightGCN propagation layer."""
    row, col = edge_index

    # Apply D^-0.5 to embeddings
    x_norm = x * norm.view(-1, 1)

    # Message passing: aggregate neighbor features
    out = torch.zeros_like(x)
    out.index_add_(0, row, x_norm[col])

    # Apply D^-0.5 again
    out = out * norm.view(-1, 1)

    return out
```

**Node mapping helpers:**
```python
def to_user_node_id(self, user_idx: int) -> int:
    """Convert user index (0-6039) to graph node ID."""
    return user_idx

def to_item_node_id(self, item_idx: int) -> int:
    """Convert item index (0-3705) to graph node ID."""
    return self.num_users + item_idx
```
  </action>
  <verify>
    <automated>python -c "from learning.models.lightgcn_model import LightGCN; m = LightGCN(6040, 3706, 64, 3); print('Init OK, params:', sum(p.numel() for p in m.parameters()))"</automated>
  </verify>
  <acceptance_criteria>
    - File learning/models/lightgcn_model.py exists
    - Class LightGCN inherits from nn.Module
    - __init__ accepts num_users=6040, num_items=3706, embedding_dim=64, n_layers=3
    - Embedding parameter has shape torch.Size([9746, 64])
    - propagate() method exists and performs symmetric normalization
    - get_final_embeddings() aggregates n_layers+1 embeddings with equal weights
    - predict_rating() uses sigmoid mapping: 1 + 4 * sigmoid(dot(user_emb, item_emb))
    - fit() method exists with early stopping on val RMSE, patience=20
    - evaluate_rating() returns dict with 'rmse' and 'mae' keys
    - evaluate_ranking() returns dict with 'precision@10', 'recall@10', 'ndcg@10', 'hit_rate@10' keys
    - save() and load() methods exist for model persistence
    - All methods have proper type hints
  </acceptance_criteria>
  <done>LightGCN model class fully implemented with all required methods matching SVD model interface pattern</done>
</task>

<task type="auto">
  <name>Task 2: Create training script with early stopping</name>
  <files>learning/train_lightgcn.py</files>
  <read_first>
    - learning/train_svd.py (reference training script pattern)
    - learning/models/lightgcn_model.py (model interface)
    - learning/data/dataset.py (LightGCNDataset usage)
  </read_first>
  <action>
Create `learning/train_lightgcn.py` following the exact pattern of train_svd.py:

**File structure:**
```python
#!/usr/bin/env python3
"""Train LightGCN model and evaluate.

Usage:
    python learning/train_lightgcn.py --data-dir learning/ml-1m --output models/lightgcn_model.pth
"""

import argparse
import json
import time
import sys
from pathlib import Path
import torch

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from learning.data import MovieLensDataLoader, user_level_split
from learning.data.dataset import LightGCNDataset
from learning.models.lightgcn_model import LightGCN
from learning.evaluator import Evaluator
from learning.utils.constants import NUM_USERS


def train_lightgcn(data_dir: str, output_path: str, results_path: str):
    """Train and evaluate LightGCN model."""
    print("=" * 50)
    print("LightGCN Training")
    print("=" * 50)

    # [1/5] Load data
    print("\n[1/5] Loading MovieLens 1M...")
    loader = MovieLensDataLoader(data_dir)
    num_items = loader.num_movies
    print(f"  Users: {loader.num_users}")
    print(f"  Movies: {loader.num_movies}")
    print(f"  Ratings: {loader.num_ratings}")

    # [2/5] Split data
    print("\n[2/5] Splitting data (user-level 8:1:1)...")
    train_df, val_df, test_df = user_level_split(loader.ratings)
    print(f"  Train: {len(train_df)} ({len(train_df)/len(loader.ratings):.1%})")
    print(f"  Val: {len(val_df)} ({len(val_df)/len(loader.ratings):.1%})")
    print(f"  Test: {len(test_df)} ({len(test_df)/len(loader.ratings):.1%})")

    # [3/5] Create datasets and train
    print("\n[3/5] Creating LightGCN datasets...")
    train_dataset = LightGCNDataset(data_dir, train_df)
    val_dataset = LightGCNDataset(data_dir, val_df) if len(val_df) > 0 else None

    print("\n[4/5] Training LightGCN model...")
    print("  Config: embedding_dim=64, n_layers=3, lr=0.001, epochs=200")
    print("  Early stopping: patience=20, monitor=val_rmse")

    start_time = time.time()

    # Initialize model
    model = LightGCN(
        num_users=NUM_USERS,
        num_items=num_items,
        embedding_dim=64,
        n_layers=3,
        node_dropout=0.0,
        message_dropout=0.0
    )

    # Train with early stopping
    model.fit(
        train_dataset=train_dataset,
        val_dataset=val_dataset,
        epochs=200,
        lr=0.001,
        patience=20,
        device='cuda' if torch.cuda.is_available() else 'cpu'
    )

    train_time = time.time() - start_time
    print(f"  Training time: {train_time:.1f}s")

    # [5/5] Evaluate
    print("\n[5/5] Evaluating...")
    evaluator = Evaluator(k=10)

    # Rating prediction metrics
    print("  Computing rating metrics...")
    rating_metrics = model.evaluate_rating(test_df, evaluator)

    # Ranking metrics
    print("  Computing ranking metrics...")
    ranking_metrics = model.evaluate_ranking(test_df, evaluator, k=10)

    # Combine results
    results = {
        'model': 'LightGCN',
        'embedding_dim': 64,
        'n_layers': 3,
        'train_time': train_time,
        **rating_metrics,
        **ranking_metrics
    }

    print("\n[6/6] Saving...")
    # Save model
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    model.save(output_path)
    print(f"  Model: {output_path}")

    # Save results
    Path(results_path).parent.mkdir(parents=True, exist_ok=True)
    with open(results_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"  Results: {results_path}")

    # Print report
    print("\n" + "=" * 50)
    print("Results")
    print("=" * 50)
    evaluator.print_report(results)

    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Train LightGCN model')
    parser.add_argument('--data-dir', default='learning/ml-1m')
    parser.add_argument('--output', default='models/lightgcn_model.pth')
    parser.add_argument('--results', default='results/lightgcn_results.json')
    args = parser.parse_args()

    train_lightgcn(args.data_dir, args.output, args.results)
```

**Key differences from train_svd.py:**
1. Import LightGCNDataset instead of basic dataset
2. Import LightGCN model
3. Create LightGCNDataset instances for train/val/test
4. Pass train_dataset and val_dataset to model.fit()
5. Use num_items from loader (not hardcoded)
6. Add model config: embedding_dim=64, n_layers=3
  </action>
  <verify>
    <automated>python -c "import sys; sys.path.insert(0, '.'); from learning.train_lightgcn import train_lightgcn; print('Import OK')"</automated>
  </verify>
  <acceptance_criteria>
    - File learning/train_lightgcn.py exists
    - Script has argparse with --data-dir, --output, --results arguments
    - Default output path is 'models/lightgcn_model.pth'
    - Default results path is 'results/lightgcn_results.json'
    - Script imports LightGCNDataset from learning.data.dataset
    - Script imports LightGCN from learning.models.lightgcn_model
    - Script imports NUM_USERS from learning.utils.constants
    - Script creates LightGCN model with embedding_dim=64, n_layers=3
    - Script calls model.fit() with train_dataset and val_dataset
    - Script calls model.evaluate_rating() and model.evaluate_ranking()
    - Script saves model to output_path and results to results_path
    - Script prints formatted results using evaluator.print_report()
  </acceptance_criteria>
  <done>Training script created with argparse, early stopping, and results export</done>
</task>

<task type="auto">
  <name>Task 3: Update models __init__.py to export LightGCN</name>
  <files>learning/models/__init__.py</files>
  <read_first>
    - learning/models/__init__.py (current exports)
    - learning/models/svd_model.py (export pattern)
  </read_first>
  <action>
Update `learning/models/__init__.py` to export the LightGCN model:

```python
"""Recommendation models."""

from .svd_model import SVDModel
from .lightgcn_model import LightGCN

__all__ = ['SVDModel', 'LightGCN']
```

This allows clean imports:
```python
from learning.models import LightGCN, SVDModel
```
  </action>
  <verify>
    <automated>python -c "from learning.models import LightGCN, SVDModel; print('Exports OK:', LightGCN, SVDModel)"</automated>
  </verify>
  <acceptance_criteria>
    - File learning/models/__init__.py exists
    - __init__.py imports LightGCN from .lightgcn_model
    - __all__ list includes 'LightGCN' and 'SVDModel'
    - Import statement 'from learning.models import LightGCN' works without error
  </acceptance_criteria>
  <done>Models package exports LightGCN for clean imports</done>
</task>

</tasks>

<verification>
1. **Syntax check:** `python -m py_compile learning/models/lightgcn_model.py` passes
2. **Syntax check:** `python -m py_compile learning/train_lightgcn.py` passes
3. **Import check:** `from learning.models import LightGCN` works
4. **Model instantiation:** `LightGCN(6040, 3706, 64, 3)` creates model
5. **Training script dry-run:** `python learning/train_lightgcn.py --help` shows argparse help
</verification>

<success_criteria>
1. LightGCN model class exists in learning/models/lightgcn_model.py with:
   - 3 graph convolution layers using symmetric normalization
   - Layer aggregation with equal weights (1/3 each)
   - MSE loss for training
   - Early stopping with patience=20 monitoring val RMSE
   - Prediction formula: pred = 1 + 4 * sigmoid(user_emb · item_emb)
   - All interface methods: fit(), predict_rating(), evaluate_rating(), evaluate_ranking(), save(), load()

2. Training script exists in learning/train_lightgcn.py with:
   - argparse for --data-dir, --output, --results
   - Loads MovieLens 1M via MovieLensDataLoader
   - Splits data with user_level_split (8:1:1)
   - Creates LightGCNDataset instances
   - Trains with early stopping
   - Exports to models/lightgcn_model.pth
   - Saves results to results/lightgcn_results.json

3. models/__init__.py exports LightGCN

4. All 6 requirements LIGHT-01 through LIGHT-06 addressed:
   - LIGHT-01: Uses existing bipartite graph from Phase 1
   - LIGHT-02: Implements LightGCN graph convolution layers
   - LIGHT-03: Implements layer aggregation
   - LIGHT-04: Training on MovieLens 1M
   - LIGHT-05: Evaluation metrics computed
   - LIGHT-06: Model exported to .pth
</success_criteria>

<output>
After completion, create `.planning/phases/04-lightgcn-model/04-01-SUMMARY.md` documenting:
- LightGCN model architecture (3 layers, 64-dim embeddings, symmetric normalization)
- Training configuration (lr=0.001, Adam, early stopping)
- Interface methods and usage examples
- Key files created
</output>
