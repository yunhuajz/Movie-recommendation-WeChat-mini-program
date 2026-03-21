# Technology Stack Research

**Project:** Movie Recommendation System with SVD, NCF, and LightGCN
**Researched:** 2025-03-21
**Confidence:** HIGH (based on current PyTorch ecosystem and community consensus)

## Recommended Stack

### Core Framework

| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| PyTorch | 2.5+ | Deep learning framework | Current stable version with enhanced performance, better memory management, and native support for recommendation model training. Replaces deprecated TensorFlow 1.x from existing codebase. |
| Python | 3.10+ | Runtime environment | Project already uses Python 3.10; PyTorch 2.5 fully supports Python 3.10-3.12. Python 3.10 provides pattern matching and better type hints for ML code. |
| CUDA | 12.1+ | GPU acceleration | For training speedup on NVIDIA GPUs; CPU-only training also supported for this project scope. |

### Model Implementation Libraries

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| scikit-surprise | 1.1.4 | SVD baseline implementation | **SVD Model**: Use for classical matrix factorization baseline. Provides SVD, SVD++, NMF algorithms with built-in cross-validation and evaluation metrics (RMSE, MAE). |
| torch-geometric | 2.6+ | Graph neural networks | **LightGCN Model**: Essential for implementing graph convolution layers. Provides MessagePassing base class and sparse matrix operations for user-item interaction graphs. |
| PyTorch native | 2.5+ | NCF implementation | **NCF Model**: Implement custom neural collaborative filtering using nn.Embedding and nn.Sequential. Full control over architecture for fair comparison with LightGCN. |

### Supporting Libraries

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| numpy | 1.26+ | Numerical computing | Matrix operations, data preprocessing. Maintains compatibility with existing pickle data files. |
| pandas | 2.2+ | Data manipulation | MovieLens dataset loading and preprocessing. More efficient than 1.x versions. |
| scikit-learn | 1.4+ | Train/test split, metrics | Consistent dataset splitting (8:1:1 ratio), evaluation metrics, and preprocessing utilities. |
| scipy | 1.12+ | Sparse matrices | Efficient storage of user-item interaction matrices for LightGCN. |
| tqdm | 4.66+ | Progress bars | Training loop visualization for long-running epochs. |
| tensorboard | 2.16+ | Training visualization | Log loss curves, metrics during training. Alternative to wandb for offline experiments. |

### Development Tools

| Tool | Purpose | Notes |
|------|---------|-------|
| Jupyter Notebook | Model experimentation | Continue using existing `Final.ipynb` approach; PyTorch models can be developed interactively. |
| VS Code + Python extension | IDE | Type checking, debugging, IntelliSense for PyTorch. |
| pytest | Unit testing | Test data loaders, model forward passes, evaluation metrics. |

## Installation

```bash
# Core PyTorch (CPU-only version for development)
pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cpu

# For CUDA support (if GPU available)
# pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu121

# Model Libraries
pip install scikit-surprise==1.1.4      # SVD baseline
pip install torch-geometric==2.6.0       # LightGCN graph layers

# Data Science Stack
pip install numpy==1.26.4
pip install pandas==2.2.1
pip install scikit-learn==1.4.2
pip install scipy==1.12.0

# Utilities
pip install tqdm==4.66.2
pip install tensorboard==2.16.2

# Development
pip install pytest==8.1.1
pip install jupyter==1.0.0
```

## Alternatives Considered

| Category | Recommended | Alternative | Why Not |
|----------|-------------|-------------|---------|
| SVD Implementation | scikit-surprise | implicit library | Surprise provides explicit rating prediction (required for RMSE), while implicit is optimized for implicit feedback (clicks, views). MovieLens 1M has explicit ratings (1-5 stars). |
| Graph Library | torch-geometric | DGL (Deep Graph Library) | PyG has better PyTorch integration, simpler API for LightGCN, and lighter dependencies. DGL is more powerful but overkill for bipartite user-item graphs. |
| Experiment Tracking | TensorBoard | Weights & Biases (wandb) | TensorBoard is offline, free, and sufficient for academic experiments. wandb requires account and internet, adds complexity. |
| All-in-One Framework | Custom PyTorch | RecBole | RecBole provides 100+ models including SVD, NCF, LightGCN. However, custom implementation gives better understanding for thesis writing and fair comparison control. Use RecBole only if time-constrained. |

## What NOT to Use

| Avoid | Why | Use Instead |
|-------|-----|-------------|
| TensorFlow 1.x | Deprecated, no longer maintained, incompatible with modern Python. Existing codebase uses TF 1.x API (tf.Session, tf.placeholder) which is obsolete. | PyTorch 2.5 - modern, Pythonic, better debugging |
| TensorFlow 2.x | While maintained, PyTorch is dominant in research. TF 2.x has confusing API duality (eager vs graph mode). | PyTorch 2.5 - standard for academic research |
| Surprise for NCF/LightGCN | Surprise only supports classical algorithms (SVD, KNN), not deep learning models. | Native PyTorch for NCF, torch-geometric for LightGCN |
| PyTorch Geometric for SVD | Overkill; graph libraries add unnecessary complexity for matrix factorization. | scikit-surprise for SVD baseline |
| Pickle for model serialization | Large files (~120MB noted in existing code), not version-control friendly, security concerns. | PyTorch native .pt/.pth format (smaller, safer) |
| SQLite for experiment tracking | No querying capability for comparing runs, no visualization. | TensorBoard logs or simple CSV logging |

## Stack Patterns by Model

**For SVD (Baseline):**
- Use scikit-surprise's SVD class
- Grid search for factors (latent dimensions): [50, 100, 200]
- Built-in cross-validation for hyperparameter tuning
- **Why**: Simple, fast, establishes lower bound for comparison

**For NCF (Neural Collaborative Filtering):**
- Custom PyTorch implementation following He et al. 2017 paper
- Architecture: Embedding layers -> Concatenation -> Multi-layer MLP -> Sigmoid
- Loss: Binary cross-entropy (treat as implicit feedback) or MSE (explicit)
- **Why**: Full control over architecture for fair comparison with LightGCN

**For LightGCN (Graph Neural Network):**
- PyTorch Geometric for graph convolution operations
- Simplified GCN without feature transformation and non-linearity (per original paper)
- Layer combination: weighted sum of embeddings from all layers
- **Why**: State-of-the-art for bipartite recommendation graphs, thesis innovation point

## Version Compatibility

| Package | Compatible With | Notes |
|---------|-----------------|-------|
| torch 2.5.1 | Python 3.10-3.12 | Project uses Python 3.10, fully compatible |
| torch-geometric 2.6.0 | torch 2.3+ | Requires matching PyTorch version |
| scikit-surprise 1.1.4 | numpy 1.26+, Python 3.10+ | Stable, widely used |
| numpy 1.26.4 | torch 2.5+, pandas 2.2+ | Avoid numpy 2.0 (breaking changes) |

## Model Training Considerations

**Hardware:**
- CPU training: Sufficient for MovieLens 1M (6K users, 4K movies)
- GPU training: Optional 5-10x speedup for NCF/LightGCN

**Expected Training Times (MovieLens 1M):**
- SVD: < 1 minute (CPU)
- NCF: 5-15 minutes (CPU), 1-3 minutes (GPU)
- LightGCN: 10-30 minutes (CPU), 2-5 minutes (GPU)

**Memory Requirements:**
- SVD: < 500MB RAM
- NCF: ~1-2GB RAM (batch processing)
- LightGCN: ~2-4GB RAM (sparse graph storage)

## Sources

- PyTorch 2.5 Release Notes - https://pytorch.org/blog/ (official documentation)
- scikit-surprise documentation - https://surprise.readthedocs.io/ (verified SVD implementation)
- PyTorch Geometric documentation - https://pytorch-geometric.readthedocs.io/ (graph neural networks)
- LightGCN paper (He et al., SIGIR 2020) - https://arxiv.org/abs/2002.02126 (original algorithm)
- NCF paper (He et al., WWW 2017) - https://arxiv.org/abs/1708.05031 (neural collaborative filtering)
- MovieLens dataset documentation - https://grouplens.org/datasets/movielens/ (dataset specifications)

---

**Recommendation:** Install PyTorch 2.5.1 with CPU support first. GPU support can be added later if hardware available. Use virtual environment to isolate dependencies from existing Django project.
