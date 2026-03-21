# Architecture Patterns

**Domain:** Movie Recommendation System (Academic/Graduation Project)
**Researched:** 2026-03-21
**Confidence:** HIGH (based on existing codebase analysis + established patterns)

---

## Standard Recommendation System Architecture

### System Overview

Modern recommendation systems typically follow a layered architecture that separates concerns between data ingestion, model serving, and client presentation. For an academic project comparing multiple algorithms (SVD, NCF, LightGCN), a simplified three-tier pattern is most appropriate.

```
┌─────────────────────────────────────────────────────────────────┐
│                      PRESENTATION LAYER                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │   WeChat    │  │   Mobile    │  │    Web      │             │
│  │   Mini App  │  │    App      │  │   Client    │             │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘             │
├─────────┴────────────────┴────────────────┴─────────────────────┤
│                        API LAYER                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                  Django REST API                         │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐  │   │
│  │  │  Movie   │  │ Recommend│  │  History │  │  Rank  │  │   │
│  │  │   API    │  │   API    │  │   API    │  │  API   │  │   │
│  │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └───┬────┘  │   │
│  └───────┼─────────────┼─────────────┼────────────┼────────┘   │
├──────────┴─────────────┴─────────────┴────────────┴─────────────┤
│                   RECOMMENDATION ENGINE                          │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              Model Abstraction Layer                     │   │
│  │  ┌────────┐  ┌────────┐  ┌────────┐  ┌──────────────┐  │   │
│  │  │  SVD   │  │  NCF   │  │LightGCN│  │Model Selector│  │   │
│  │  │ Model  │  │ Model  │  │ Model  │  │  (Router)    │  │   │
│  │  └──┬─────┘  └──┬─────┘  └──┬─────┘  └──────┬───────┘  │   │
│  └─────┼───────────┼───────────┼───────────────┼──────────┘   │
├────────┴───────────┴───────────┴───────────────┴───────────────┤
│                        DATA LAYER                                │
│  ┌────────────┐  ┌────────────┐  ┌────────────────────────┐   │
│  │  SQLite    │  │   Pickle   │  │    MovieLens 1M        │   │
│  │   (Meta)   │  │ (Embeddings)│  │     Dataset            │   │
│  └────────────┘  └────────────┘  └────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

### Component Responsibilities

| Component | Responsibility | Implementation in This Project |
|-----------|----------------|--------------------------------|
| **Presentation Layer** | User interface, recommendation display, user interactions | WeChat Mini Program (native) |
| **API Layer** | HTTP request handling, routing, response serialization | Django REST Framework |
| **Recommendation Engine** | Model inference, similarity computation, ranking | Python modules (SVD/NCF/LightGCN) |
| **Model Abstraction** | Unified interface for different algorithms | Model selector/router pattern |
| **Data Layer** | Embeddings storage, metadata, raw data | Pickle files + SQLite |

---

## Recommended Project Structure

For the graduation project comparing three recommendation algorithms, organize code to facilitate experimentation and clean deployment:

```
YTCL1003-movierecommend/
├── wechatdevs/                    # Frontend: WeChat Mini Program
│   ├── pages/
│   │   ├── movies/               # Main recommendation page
│   │   ├── detail/               # Movie detail page
│   │   ├── rank/                 # Leaderboard page
│   │   └── history/              # Recommendation history
│   ├── utils/
│   └── app.js
│
├── backend/                       # Backend: Django API
│   ├── config/                   # Project settings
│   ├── api/                      # API endpoints
│   │   ├── views.py             # HTTP handlers
│   │   ├── urls.py              # Routing
│   │   └── serializers.py       # Data serialization
│   └── recommend/                # Recommendation core
│       ├── __init__.py
│       ├── models/              # Database models
│       └── services/            # Business logic
│
├── models/                        # ML: All recommendation algorithms
│   ├── data/                     # Dataset & preprocessing
│   │   ├── loader.py            # Unified data loader
│   │   ├── preprocessor.py      # Data cleaning
│   │   └── splitter.py          # Train/val/test split
│   ├── svd/                      # SVD baseline
│   │   ├── model.py             # Surprise SVD wrapper
│   │   ├── train.py             # Training script
│   │   └── evaluate.py          # Evaluation metrics
│   ├── ncf/                      # Neural Collaborative Filtering
│   │   ├── model.py             # PyTorch NCF implementation
│   │   ├── train.py             # Training script
│   │   └── evaluate.py          # Evaluation metrics
│   ├── lightgcn/                 # LightGCN (innovation point)
│   │   ├── model.py             # Graph neural network
│   │   ├── graph_builder.py     # User-item graph construction
│   │   ├── train.py             # Training script
│   │   └── evaluate.py          # Evaluation metrics
│   └── common/                   # Shared utilities
│       ├── evaluator.py         # Unified evaluation (RMSE, Precision@K, etc.)
│       ├── trainer.py           # Base training loop
│       └── config.py            # Hyperparameters
│
├── experiments/                   # Experiment tracking
│   ├── results/                  # Output metrics
│   ├── plots/                    # Visualization
│   └── compare.py               # Model comparison script
│
├── deployment/                    # Production deployment
│   ├── model_selector.py        # Select best model
│   ├── api_wrapper.py           # Django integration
│   └── requirements.txt
│
└── docs/                         # Documentation
    ├── thesis/                   # Thesis chapters
    └── diagrams/                 # Architecture diagrams
```

### Structure Rationale

- **`models/`:** Separates each algorithm into its own module for clean experimentation and comparison. Common utilities reduce code duplication.
- **`backend/`:** Django-specific code isolated from ML code. API layer thin, delegates to recommendation services.
- **`experiments/`:** Centralized location for results, making comparison and thesis writing easier.
- **`deployment/`:** Clean handoff between research (training) and production (API serving).

---

## Architectural Patterns

### Pattern 1: Model Abstraction Layer (Strategy Pattern)

**What:** Unified interface wrapping different recommendation algorithms. Each model (SVD, NCF, LightGCN) implements the same interface: `fit()`, `predict()`, `recommend()`.

**When to use:** When comparing multiple algorithms or swapping models in production without changing client code.

**Trade-offs:**
- **Pros:** Easy A/B testing, clean separation, simplified API
- **Cons:** May hide algorithm-specific optimizations, lowest common denominator interface

**Example:**
```python
# models/common/base.py
from abc import ABC, abstractmethod

class BaseRecommender(ABC):
    @abstractmethod
    def fit(self, train_data):
        pass

    @abstractmethod
    def recommend(self, user_id, movie_id, top_k=5):
        """Return list of (movie_id, score) tuples"""
        pass

    @abstractmethod
    def evaluate(self, test_data):
        """Return dict of metrics: RMSE, Precision@K, etc."""
        pass

# models/svd/model.py
from surprise import SVD, Dataset, Reader

class SVDRecommender(BaseRecommender):
    def __init__(self, n_factors=200):
        self.model = SVD(n_factors=n_factors)

    def fit(self, train_data):
        self.model.fit(train_data)

    def recommend(self, user_id, movie_id, top_k=5):
        # SVD-specific implementation
        pass
```

### Pattern 2: Repository Pattern for Data Access

**What:** Abstract data access behind interface. Business logic doesn't know if data comes from SQLite, pickle files, or API.

**When to use:** When data sources may change or when testing requires mocking data.

**Trade-offs:**
- **Pros:** Testability, flexibility to change storage
- **Cons:** Additional abstraction layer, slight overhead

**Example:**
```python
# backend/recommend/repositories.py
class MovieRepository:
    def __init__(self, pickle_path=None, db_connection=None):
        self.pickle_path = pickle_path
        self.db = db_connection

    def get_movie_by_id(self, movie_id):
        # Load from pickle or DB
        pass

    def get_all_movies(self):
        pass

class EmbeddingRepository:
    """Handles loading pre-computed embeddings"""
    def __init__(self, embeddings_path):
        self.embeddings = self._load(embeddings_path)

    def get_user_embedding(self, user_id):
        pass

    def get_movie_embedding(self, movie_id):
        pass
```

### Pattern 3: Feature Store Pattern (Simplified)

**What:** Pre-compute and store features (embeddings) for fast inference. Separate offline training from online serving.

**When to use:** When model inference is too slow for real-time or when features are reused across models.

**Trade-offs:**
- **Pros:** Fast inference, reduced compute at request time
- **Cons:** Stale features, storage overhead, additional pipeline complexity

**Example:**
```python
# Feature generation (offline)
def generate_embeddings(model, data, output_path):
    """Pre-compute and save embeddings after training"""
    user_embeddings = model.get_user_embeddings(data.users)
    movie_embeddings = model.get_movie_embeddings(data.movies)

    pickle.dump({
        'users': user_embeddings,
        'movies': movie_embeddings,
        'model_name': model.name,
        'timestamp': datetime.now()
    }, open(output_path, 'wb'))

# Feature serving (online)
class EmbeddingService:
    def __init__(self, embeddings_file):
        self.data = pickle.load(open(embeddings_file, 'rb'))

    def compute_similarity(self, movie_id, top_k=5):
        # Fast cosine similarity using pre-computed embeddings
        pass
```

---

## Data Flow

### Request Flow (Recommendation)

```
User selects movie
       ↓
WeChat Mini Program
       ↓ (HTTP POST)
Django API (views.py)
       ↓
Model Selector (chooses SVD/NCF/LightGCN)
       ↓
Recommendation Service
       ↓
Embedding Repository (load pickle files)
       ↓
Similarity Computation (cosine/dot product)
       ↓
Top-K Ranking
       ↓
JSON Response
       ↓
Mini Program displays
```

### Offline Training Flow

```
Raw MovieLens Data
       ↓
Data Loader (ratings.dat, movies.dat)
       ↓
Preprocessing (encoding, splitting 8:1:1)
       ↓
┌──────┴──────┬─────────────┬─────────────┐
↓             ↓             ↓             ↓
SVD        NCF            LightGCN      Evaluation
Training   Training       Training      (All models)
↓             ↓             ↓             ↓
Model      Model          Model         Comparison
.pkl       .pth           .pth          Table/Plots
↓             ↓             ↓             ↓
Embeddings Embeddings     Embeddings    Thesis
.pickle    .pickle        .pickle       Chapter 4
```

### Key Data Flows

1. **Training Flow:** MovieLens 1M → Preprocessing → Three parallel training pipelines → Evaluation → Best model selection
2. **Serving Flow:** User request → Model selector → Pre-computed embeddings → Similarity calculation → Ranked recommendations
3. **History Flow:** Recommendation generated → Record to SQLite → Retrieved on history page

---

## Scaling Considerations

For a graduation project, scale is limited. However, understanding scaling patterns helps design clean architecture.

| Scale | Architecture Adjustments |
|-------|--------------------------|
| **1 user (development)** | Monolith fine, SQLite acceptable, load pickles on each request |
| **10-100 users (demo)** | Cache embeddings in memory, connection pooling, basic rate limiting |
| **1K-10K users (production)** | PostgreSQL instead of SQLite, Redis for caching, model inference service separated from API |
| **100K+ users** | Microservices, model serving via dedicated inference servers (TorchServe/TF Serving), CDN for static assets |

### Scaling Priorities (if needed)

1. **First bottleneck:** Pickle file loading on every request
   - **Fix:** Load once at startup, keep in memory

2. **Second bottleneck:** Synchronous model inference
   - **Fix:** Async task queue (Celery) for non-blocking API

3. **Third bottleneck:** Database writes (history logging)
   - **Fix:** Batch writes, separate read/write paths

---

## Anti-Patterns

### Anti-Pattern 1: Loading Model Data on Every Request

**What people do:** Opening and loading pickle files inside the request handler.

**Why it's wrong:** 120MB+ data loaded per request causes massive latency and memory pressure.

**Do this instead:** Load embeddings once at application startup, store in memory or use caching layer.

```python
# WRONG: In views.py
def recommend(request):
    data = pickle.load(open('preprocess.p', 'rb'))  # 120MB every request!
    ...

# RIGHT: Load at startup
# settings.py or app initialization
EMBEDDINGS = pickle.load(open('preprocess.p', 'rb'))

def recommend(request):
    data = EMBEDDINGS  # Just reference, no loading
    ...
```

### Anti-Pattern 2: Tight Coupling Between Model and API

**What people do:** Direct TensorFlow/PyTorch code in Django views, model-specific logic scattered.

**Why it's wrong:** Can't swap models, hard to test, deployment complexity.

**Do this instead:** Clear abstraction layer, dependency injection.

```python
# WRONG: views.py
def recommend(request):
    import tensorflow as tf
    model = tf.keras.models.load_model('model.h5')
    ...

# RIGHT: services/recommender.py
class RecommendationService:
    def __init__(self, model: BaseRecommender):
        self.model = model

    def recommend(self, user_id, movie_id):
        return self.model.recommend(user_id, movie_id)
```

### Anti-Pattern 3: Mixed Training and Serving Code

**What people do:** Jupyter notebook code directly copy-pasted into production API.

**Why it's wrong:** Training code includes data exploration, visualization, experimentation — unnecessary and risky in production.

**Do this instead:** Separate research code (notebooks) from production code (modules). Export only model artifacts.

```
research/
  Final.ipynb          # Exploration, training, experiments

models/
  ncf/
    model.py           # Clean production model class
    train.py           # Training script (exports artifacts)
    evaluate.py        # Evaluation script
```

### Anti-Pattern 4: Hardcoded Paths and Magic Numbers

**What people do:** Paths like `'learning/preprocess.p'` and numbers like `3883` (movie count) hardcoded throughout.

**Why it's wrong:** Brittle, hard to configure, breaks when structure changes.

**Do this instead:** Configuration objects, constants files.

```python
# config.py
import os

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / 'learning'

class Config:
    MOVIE_COUNT = 3883
    USER_COUNT = 6040
    EMBEDDING_DIM = 200
    PREPROCESS_PATH = DATA_DIR / 'preprocess.p'
    MOVIE_MATRICS_PATH = DATA_DIR / 'movie_matrics.p'
```

---

## Integration Points

### Internal Boundaries

| Boundary | Communication | Notes |
|----------|---------------|-------|
| **Mini Program ↔ Django API** | HTTP/REST JSON | WeChat requires HTTPS in production; currently HTTP for development |
| **Django Views ↔ ML Models** | Python function calls | Use dependency injection for testability |
| **Training ↔ Serving** | Pickle/PyTorch files | Export trained model artifacts; version control the code, not the artifacts |
| **Model Comparison ↔ Thesis** | CSV/PNG files | Generate evaluation tables and plots for paper |

### External Services

| Service | Integration Pattern | Notes |
|---------|---------------------|-------|
| **WeChat Auth** | OAuth2 (optional) | For user identification; can defer to local storage for simplicity |
| **MovieLens Dataset** | Download + local storage | Static dataset, no API needed |

---

## Build Order Implications

Based on component dependencies, recommended build order:

1. **Data Layer** (Day 1)
   - Unified data loader
   - Train/val/test split (8:1:1)
   - Graph builder for LightGCN

2. **Common Utilities** (Day 1)
   - Base recommender interface
   - Evaluation metrics (RMSE, Precision@K, Recall@K, NDCG)

3. **SVD Model** (Day 2)
   - Simplest baseline, validates pipeline
   - Training and evaluation

4. **NCF Model** (Day 2-3)
   - PyTorch implementation
   - Training and evaluation

5. **LightGCN Model** (Day 3-4)
   - Graph construction
   - Training and evaluation

6. **Comparison & Selection** (Day 5)
   - Run all evaluations
   - Generate comparison tables/plots
   - Select best model

7. **Django API** (Day 6)
   - Model abstraction layer
   - API endpoints

8. **Mini Program Updates** (Day 7-8)
   - New pages (detail, rank, history)
   - Model indicator display

**Critical Dependency Path:**
```
Data → Common → SVD → NCF → LightGCN → Comparison → API → Frontend
```

**Parallelizable:**
- Mini Program UI can be built while models training
- API endpoint structure can be defined early

---

## Sources

- Existing codebase analysis: `CLAUDE.md`, `.planning/codebase/ARCHITECTURE.md`
- Project requirements: `.planning/PROJECT.md`, `plan.md`
- Academic papers: LightGCN (SIGIR 2020), NCF (WWW 2017), SVD (Netflix Prize)
- Industry patterns: Netflix recommendation system architecture (blog posts, conference talks)
- Design patterns: Strategy Pattern, Repository Pattern (Martin Fowler, "Patterns of Enterprise Application Architecture")

---

*Architecture research for: YTCL1003 Movie Recommendation System*
*Researched: 2026-03-21*
