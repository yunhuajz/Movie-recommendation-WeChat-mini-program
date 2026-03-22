# Phase 6: Django Backend - Research

**Researched:** 2026-03-22
**Domain:** Django REST API + PyTorch Model Integration
**Confidence:** HIGH

## Summary

This phase integrates the trained NCF (Neural Collaborative Filtering) model into the Django backend, replacing the legacy pickle-based recommendation system. Key challenges include: (1) designing a Strategy pattern abstraction for the recommender interface to allow future model swapping, (2) implementing global model caching at Django startup to avoid per-request loading overhead, (3) importing MovieLens metadata into Django ORM models via data migrations, and (4) creating a standardized API response envelope for consistent frontend communication.

The NCF model (selected as best from Phase 5) uses PyTorch and requires careful handling of user/item ID mappings. The model checkpoint includes not just weights but also ID-to-index mappings and configuration needed for inference.

**Primary recommendation:** Use Django AppConfig.ready() for eager model loading, implement Strategy pattern with abstract Recommender class, use RunPython data migration for MovieLens import, and standardize on envelope format `{success, data, error, meta}` for all API responses.

---

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- **Loading strategy:** Eager loading at Django app startup using AppConfig.ready()
- **Abstraction pattern:** Strategy pattern with Recommender interface, NCFRecommender implements predict(), recommend_for_movie(), recommend_similar_movies()
- **Model path:** Environment variable `NCF_MODEL_PATH` with fallback to `'models/ncf_model.pth'`
- **Prediction method:** Compute on-demand through model forward pass (no embedding caching)
- **Error handling:** Model load failures at startup should raise exception to fail fast
- **API Response Format:** Standardized envelope: `{ "success": boolean, "data": any, "error": string|null, "meta": object }`
- **Pagination:** Optional `?page=1&limit=20` parameters; default limit 20
- **Recommendation History Schema:** One row per recommended movie (not per request)
  - `user_id` (CharField, 36 chars): Client-generated UUID from WeChat storage
  - `movie_id` (IntegerField): Recommended movie ID
  - `source_movie_id` (IntegerField): Movie that triggered recommendation
  - `model_name` (CharField, 20 chars): 'NCF' or future model names
  - `timestamp` (DateTimeField): When recommendation was made
- **Movie Metadata Storage:** Import MovieLens movies.dat into Django models via data migration
- **Genre handling:** Many-to-many relationship: Movie <-> Genre

### Claude's Discretion
- Exact ORM query implementation details
- Model loading error messages
- Migration dependency ordering
- Genre name normalization (strip whitespace, handle case)

### Deferred Ideas (OUT OF SCOPE)
- Model ensemble (combine multiple models) — NCF is best
- Real-time recommendation updates — requires online learning infrastructure
- API rate limiting — can be added later if needed
- Cache backends (Redis) — SQLite is sufficient for thesis
- User authentication system — out of scope per PROJECT.md
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| API-01 | Model abstraction layer (Strategy Pattern) | Strategy pattern with abstract base class; NCFRecommender implements interface; enables model swapping |
| API-02 | Type filter API (/api/movies/genre/<genre>/) | Many-to-many Movie-Genre relationship; ORM filter with `genres__name__iexact` |
| API-03 | Popular movies API (/api/movies/top/popular/) | ORM aggregation: `Count('ratings')` ordered descending |
| API-04 | Rating-based API (/api/movies/top/rating/) | ORM aggregation: `Avg('ratings__rating')` with `Min(Count('ratings'), 50)` filter |
| API-05 | Movie detail API (/api/movies/detail/<movie_id>/) | Standard Django ORM `get()` with envelope response |
| API-06 | Recommendation history recording API | POST endpoint; creates RecommendationHistory records; one row per movie |
| API-07 | History query API | GET endpoint; filter by user_id; order by timestamp desc; pagination |
| API-08 | Global model cache | AppConfig.ready() initialization; module-level singleton pattern |
| API-09 | Deploy NCF model for recommendations | NCFModel.load() from checkpoint; predict_rating() for inference; handle cold start with global_mean |
</phase_requirements>

---

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Django | 2.2 LTS | Web framework | Already in project; stable LTS version |
| PyTorch | 1.x+ | Model inference | Required for NCF model loading and prediction |
| NumPy | 1.x+ | Numerical operations | Already used in project; tensor handling |
| Pandas | 1.x+ | Data manipulation | For ratings data aggregation |
| SQLite | 3.x | Database | Sufficient for thesis scale (6k users, 3.8k movies) |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| python-dotenv | 0.19+ | Environment variables | For NCF_MODEL_PATH configuration |
| Django REST Framework | - | API toolkit | Optional; current project uses raw Django views |

### Installation
```bash
# PyTorch (CPU version sufficient for inference)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# Environment management
pip install python-dotenv
```

**Version verification:**
- Django 2.2.x (current in project: 2.2)
- PyTorch: Must support loading checkpoints from training environment

---

## Architecture Patterns

### Recommended Project Structure
```
django/mysite/
├── connTest/
│   ├── __init__.py
│   ├── apps.py                 # AppConfig with ready() for model loading
│   ├── models.py               # Movie, Genre, Rating, RecommendationHistory
│   ├── views.py                # API endpoints
│   ├── urls.py                 # URL routing
│   ├── recommender/            # NEW: Strategy pattern implementation
│   │   ├── __init__.py
│   │   ├── base.py             # Abstract Recommender interface
│   │   ├── ncf_recommender.py  # NCF implementation
│   │   └── registry.py         # Global model singleton
│   └── migrations/
│       └── 0002_import_movielens_data.py  # Data migration
├── mysite/
│   ├── settings.py
│   └── urls.py
└── models/
    └── ncf_model.pth           # Trained model checkpoint
```

### Pattern 1: Strategy Pattern for Recommender Interface
**What:** Abstract base class defining common recommendation interface, concrete implementations for different models.
**When to use:** When you need to support multiple recommendation algorithms with same API.
**Example:**
```python
# Source: Based on Django + Strategy pattern best practices
from abc import ABC, abstractmethod
from typing import List, Dict, Optional

class Recommender(ABC):
    """Abstract base class for recommendation strategies."""

    @abstractmethod
    def predict_rating(self, user_id: int, movie_id: int) -> float:
        """Predict rating for user-movie pair."""
        pass

    @abstractmethod
    def recommend_for_movie(self, movie_id: int, top_k: int = 5) -> List[Dict]:
        """Recommend movies based on a source movie."""
        pass

    @abstractmethod
    def recommend_similar_movies(self, movie_id: int, top_k: int = 5) -> List[Dict]:
        """Recommend similar movies (content-based)."""
        pass

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Return model identifier."""
        pass

class NCFRecommender(Recommender):
    """Neural Collaborative Filtering implementation."""

    def __init__(self, model_path: str):
        from learning.models.ncf_model import NCFModel
        self.model = NCFModel.load(model_path)
        self._model_name = "NCF"

    def predict_rating(self, user_id: int, movie_id: int) -> float:
        return self.model.predict_rating(user_id, movie_id)

    def recommend_for_movie(self, movie_id: int, top_k: int = 5) -> List[Dict]:
        # Implementation using model predictions
        pass

    def recommend_similar_movies(self, movie_id: int, top_k: int = 5) -> List[Dict]:
        # Implementation using embedding similarity
        pass

    @property
    def model_name(self) -> str:
        return self._model_name
```

### Pattern 2: Global Model Cache via AppConfig
**What:** Initialize model once at Django startup using AppConfig.ready() hook.
**When to use:** When you need expensive resources loaded once and shared across requests.
**Example:**
```python
# Source: Django documentation - Applications
# connTest/apps.py
from django.apps import AppConfig

class ConntestConfig(AppConfig):
    name = 'connTest'
    verbose_name = 'Connection Test'

    def ready(self):
        """Called when Django starts."""
        import os
        from connTest.recommender.registry import initialize_recommender

        model_path = os.environ.get('NCF_MODEL_PATH', 'models/ncf_model.pth')
        initialize_recommender(model_path)
```

```python
# connTest/recommender/registry.py
_recommender_instance = None

def initialize_recommender(model_path: str):
    """Initialize global recommender singleton."""
    global _recommender_instance
    from .ncf_recommender import NCFRecommender
    _recommender_instance = NCFRecommender(model_path)

def get_recommender():
    """Get the global recommender instance."""
    if _recommender_instance is None:
        raise RuntimeError("Recommender not initialized. Check AppConfig.ready()")
    return _recommender_instance
```

### Pattern 3: Standardized API Response Envelope
**What:** Consistent response format for all API endpoints with success flag, data payload, error message, and metadata.
**When to use:** When building APIs consumed by multiple clients (WeChat Mini Program).
**Example:**
```python
# Source: Common REST API patterns
from django.http import JsonResponse
from typing import Any, Optional, Dict

def api_response(
    data: Any = None,
    success: bool = True,
    error: Optional[str] = None,
    meta: Optional[Dict] = None,
    status: int = 200
) -> JsonResponse:
    """Create standardized API response envelope."""
    response = {
        "success": success,
        "data": data,
        "error": error,
        "meta": meta or {}
    }
    return JsonResponse(response, status=status, json_dumps_params={'ensure_ascii': False})

def api_error(message: str, status: int = 400, meta: Optional[Dict] = None) -> JsonResponse:
    """Create error response."""
    return api_response(success=False, error=message, meta=meta, status=status)

# Usage in views
def movie_detail(request, movie_id):
    try:
        movie = Movie.objects.get(pk=movie_id)
        return api_response(data=movie.to_dict())
    except Movie.DoesNotExist:
        return api_error("Movie not found", status=404)
```

### Pattern 4: Many-to-Many Movie-Genre Relationship
**What:** Django ManyToManyField for flexible genre assignment.
**When to use:** When movies can have multiple genres and genres apply to multiple movies.
**Example:**
```python
# Source: Django ORM documentation
from django.db import models

class Genre(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class Movie(models.Model):
    movie_id = models.IntegerField(primary_key=True)  # MovieLens ID
    title = models.CharField(max_length=200)
    year = models.IntegerField(null=True, blank=True)
    genres = models.ManyToManyField(Genre, related_name='movies')

    def to_dict(self):
        return {
            'movie_id': self.movie_id,
            'title': self.title,
            'year': self.year,
            'genres': [g.name for g in self.genres.all()]
        }
```

### Pattern 5: Data Migration for MovieLens Import
**What:** Django RunPython migration to import movies.dat data automatically.
**When to use:** When you need to seed database on deployment without manual steps.
**Example:**
```python
# Source: Django documentation - Data Migrations
from django.db import migrations

def import_movielens_data(apps, schema_editor):
    """Import MovieLens movies.dat into Django models."""
    Movie = apps.get_model('connTest', 'Movie')
    Genre = apps.get_model('connTest', 'Genre')

    # Path to movies.dat
    data_path = 'learning/ml-1m/movies.dat'

    with open(data_path, 'r', encoding='latin-1') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # Format: MovieID::Title::Genres
            parts = line.split('::')
            if len(parts) != 3:
                continue

            movie_id = int(parts[0])
            title_year = parts[1]
            genres_str = parts[2]

            # Extract year from title
            import re
            year_match = re.search(r'\((\d{4})\)$', title_year)
            year = int(year_match.group(1)) if year_match else None
            title = re.sub(r'\s*\(\d{4}\)$', '', title_year)

            # Create movie
            movie, _ = Movie.objects.get_or_create(
                movie_id=movie_id,
                title=title,
                year=year
            )

            # Add genres
            for genre_name in genres_str.split('|'):
                genre_name = genre_name.strip()
                if genre_name:
                    genre, _ = Genre.objects.get_or_create(name=genre_name)
                    movie.genres.add(genre)

def reverse_import(apps, schema_editor):
    """Reverse migration - clear imported data."""
    Movie = apps.get_model('connTest', 'Movie')
    Genre = apps.get_model('connTest', 'Genre')
    Movie.objects.all().delete()
    Genre.objects.all().delete()

class Migration(migrations.Migration):
    dependencies = [
        ('connTest', '0001_initial'),  # Depends on initial migration
    ]

    operations = [
        migrations.RunPython(import_movielens_data, reverse_import),
    ]
```

### Pattern 6: Recommendation History Model
**What:** Model to track recommendations with user ID, movie ID, source, model, and timestamp.
**When to use:** When you need to audit recommendations and support history queries.
**Example:**
```python
from django.db import models
from django.utils import timezone

class RecommendationHistory(models.Model):
    """Track recommendations made to users."""
    user_id = models.CharField(max_length=36, db_index=True)  # UUID from WeChat
    movie_id = models.IntegerField()
    source_movie_id = models.IntegerField()
    model_name = models.CharField(max_length=20)
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user_id', '-timestamp']),
        ]

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'movie_id': self.movie_id,
            'source_movie_id': self.source_movie_id,
            'model_name': self.model_name,
            'timestamp': self.timestamp.isoformat(),
        }
```

### Anti-Patterns to Avoid
- **Per-request model loading:** Loading pickle/.pth files on every API call causes massive overhead; use global cache instead
- **Synchronous model inference in views:** For large models, consider async; NCF is fast enough for synchronous
- **Raw SQL for simple queries:** Use Django ORM for portability; only use raw SQL for complex aggregations
- **Missing error handling:** Model prediction can fail for unknown users/items; always handle gracefully

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Model singleton management | Custom thread-safe singleton | Django AppConfig.ready() | Django handles app lifecycle; proper initialization order |
| Pagination | Manual offset/limit calculation | Django Paginator | Handles edge cases, page validation, count queries |
| Genre filtering | String matching on concatenated genres | ManyToManyField with ORM | Proper indexing, query optimization, data integrity |
| API response formatting | Manual json.dumps | JsonResponse with envelope function | Consistent structure, proper content-type, charset |
| Model loading from checkpoint | Manual state dict loading | NCFModel.load() classmethod | Checkpoint includes mappings and metadata |
| Data seeding | Manual import scripts | Django data migrations | Runs automatically on deploy, reversible, version controlled |

**Key insight:** The NCF model already has a well-designed load/save interface. Don't try to rebuild this - use `NCFModel.load()` which handles state dict, mappings, and configuration in one call.

---

## Common Pitfalls

### Pitfall 1: Model Loading Failures at Startup
**What goes wrong:** NCF model fails to load (file not found, version mismatch), causing Django to crash on startup.
**Why it happens:** AppConfig.ready() runs during import, before server is ready to serve requests.
**How to avoid:** Fail fast with clear error message; validate model path in settings; use try/except in ready() with informative logging.
**Warning signs:** Django won't start; ImportError in logs; "Module not found" errors.

### Pitfall 2: ID Mapping Confusion
**What goes wrong:** Movie IDs in database don't match model's expected indices causing wrong predictions or crashes.
**Why it happens:** NCF model uses 0-indexed internal indices; MovieLens uses 1-indexed IDs; model has `user_id_map` and `item_id_map` for conversion.
**How to avoid:** Always use `NCFModel.predict_rating(user_id, movie_id)` which handles mapping internally; don't access embeddings directly.
**Warning signs:** Predictions seem random; KeyError on user/movie lookup; cold start fallback triggering excessively.

### Pitfall 3: PyTorch Thread Safety
**What goes wrong:** Model inference fails under concurrent requests.
**Why it happens:** PyTorch models have thread-local state; Django is multi-threaded.
**How to avoid:** Use `torch.no_grad()` context; don't modify model state during inference; consider `model.eval()` on load.
**Warning signs:** Intermittent crashes under load; "RuntimeError: Expected all tensors to be on the same device".

### Pitfall 4: Memory Leak from Global Model
**What goes wrong:** Memory usage grows over time as model stays in memory.
**Why it happens:** Model is loaded once and never freed; PyTorch keeps computation graphs.
**How to avoid:** This is expected behavior - model must stay resident; ensure sufficient memory (NCF model ~10-20MB); use `with torch.no_grad():` to prevent graph buildup.
**Warning signs:** Gradual memory growth; OOM errors after many requests.

### Pitfall 5: Genre Name Normalization Issues
**What goes wrong:** "Action" vs "Action " (trailing space) creates duplicate genres.
**Why it happens:** MovieLens data may have inconsistent formatting.
**How to avoid:** Strip whitespace; normalize case; use get_or_create with normalized name.
**Warning signs:** Duplicate genres in database; filtering missing movies.

---

## Code Examples

### NCFRecommender Implementation
```python
# connTest/recommender/ncf_recommender.py
import torch
from typing import List, Dict
from .base import Recommender
from learning.models.ncf_model import NCFModel

class NCFRecommender(Recommender):
    """Neural Collaborative Filtering recommender."""

    def __init__(self, model_path: str):
        self.model = NCFModel.load(model_path)
        self.model.eval()  # Set to evaluation mode
        self._model_name = "NCF"

    def predict_rating(self, user_id: int, movie_id: int) -> float:
        """Predict rating using NCF model."""
        with torch.no_grad():
            return self.model.predict_rating(user_id, movie_id)

    def recommend_for_movie(self, movie_id: int, top_k: int = 5) -> List[Dict]:
        """Collaborative filtering: users who liked this also liked..."""
        # Implementation: Find users who rated this movie highly,
        # predict their ratings for all movies, return top_k
        pass

    def recommend_similar_movies(self, movie_id: int, top_k: int = 5) -> List[Dict]:
        """Content-based: movies with similar embeddings."""
        # Implementation: Use movie embeddings to find similar movies
        pass

    @property
    def model_name(self) -> str:
        return self._model_name
```

### API View with Pagination
```python
# connTest/views.py
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from .models import Movie, RecommendationHistory
from .recommender.registry import get_recommender
from .utils import api_response, api_error

@require_http_methods(["GET"])
def movies_by_genre(request, genre):
    """GET /api/movies/genre/<genre>/"""
    page = int(request.GET.get('page', 1))
    limit = int(request.GET.get('limit', 20))

    movies = Movie.objects.filter(genres__name__iexact=genre)
    paginator = Paginator(movies, limit)

    try:
        page_obj = paginator.page(page)
    except Exception:
        return api_error("Invalid page number", status=400)

    return api_response(
        data=[m.to_dict() for m in page_obj.object_list],
        meta={
            "page": page,
            "limit": limit,
            "total": paginator.count
        }
    )

@require_http_methods(["POST"])
def record_recommendation(request):
    """POST /api/recommend/record/"""
    import json
    try:
        body = json.loads(request.body)
        history = RecommendationHistory.objects.create(
            user_id=body['user_id'],
            movie_id=body['movie_id'],
            source_movie_id=body['source_movie_id'],
            model_name=body.get('model_name', 'NCF')
        )
        return api_response(data=history.to_dict())
    except (json.JSONDecodeError, KeyError) as e:
        return api_error(f"Invalid request: {str(e)}", status=400)
```

---

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Per-request pickle loading | Global model cache at startup | Phase 6 | Eliminates 120MB+ IO per request; reduces latency from seconds to milliseconds |
| Legacy embedding-based similarity | NCF neural predictions | Phase 6 | Better accuracy; learned interactions vs handcrafted features |
| Direct movie ID as index | ID-to-index mapping | Phase 3+ | Proper handling of non-sequential MovieLens IDs |
| Hardcoded model paths | Environment variable | Phase 6 | Configurable deployment; test/prod separation |

**Deprecated/outdated:**
- Pickle-based preprocessing files (preprocess.p, movie_matrics.p): Replaced by trained NCF model
- Legacy my_data.py functions: Superseded by NCFRecommender methods

---

## Open Questions

1. **Cold Start Strategy**
   - What we know: NCF model returns `global_mean` for unknown users/items
   - What's unclear: How to handle recommendations for completely new users
   - Recommendation: Use popularity-based fallback for cold start users

2. **Batch Recommendation Performance**
   - What we know: `predict_rating()` is single prediction
   - What's unclear: Performance of predicting for all movies for ranking
   - Recommendation: Benchmark with `predict_batch()` or vectorized operations

3. **Genre Filtering Performance**
   - What we know: ManyToMany relationship with Genre
   - What's unclear: Performance with 3,883 movies and 18 genres
   - Recommendation: Add database index on genre name; monitor query time

---

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | Django TestCase + Python unittest |
| Config file | None (Django default) |
| Quick run command | `python manage.py test connTest.tests.TestModel.test_specific -v 2` |
| Full suite command | `python manage.py test connTest` |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|--------------|
| API-01 | Strategy pattern interface | unit | `python manage.py test connTest.tests.TestRecommenderInterface -v 2` | ❌ Wave 0 |
| API-02 | Genre filter returns movies | integration | `python manage.py test connTest.tests.TestGenreFilter -v 2` | ❌ Wave 0 |
| API-03 | Popular ranking correct | integration | `python manage.py test connTest.tests.TestPopularRanking -v 2` | ❌ Wave 0 |
| API-04 | Rating ranking correct | integration | `python manage.py test connTest.tests.TestRatingRanking -v 2` | ❌ Wave 0 |
| API-05 | Movie detail returns data | unit | `python manage.py test connTest.tests.TestMovieDetail -v 2` | ❌ Wave 0 |
| API-06 | History recording works | integration | `python manage.py test connTest.tests.TestHistoryRecord -v 2` | ❌ Wave 0 |
| API-07 | History query returns records | integration | `python manage.py test connTest.tests.TestHistoryQuery -v 2` | ❌ Wave 0 |
| API-08 | Global model loads at startup | integration | `python manage.py test connTest.tests.TestModelCache -v 2` | ❌ Wave 0 |
| API-09 | NCF recommendation works | integration | `python manage.py test connTest.tests.TestNCFRecommendation -v 2` | ❌ Wave 0 |

### Sampling Rate
- **Per task commit:** `python manage.py test connTest.tests.<TestClass>.<test_method> -v 2`
- **Per wave merge:** `python manage.py test connTest`
- **Phase gate:** Full suite green before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `connTest/tests/__init__.py` — test package initialization
- [ ] `connTest/tests/test_recommender.py` — recommender interface tests
- [ ] `connTest/tests/test_api.py` — API endpoint tests
- [ ] `connTest/tests/test_models.py` — model tests
- [ ] `pytest-django` or Django TestCase setup — if preferred
- [ ] Test database configuration in settings (SQLite in-memory for tests)

---

## Sources

### Primary (HIGH confidence)
- Django 2.2 Documentation - Applications (AppConfig.ready())
- Django 2.2 Documentation - Data Migrations (RunPython)
- Django 2.2 Documentation - Models (ManyToManyField)
- NCF Model Implementation: `learning/models/ncf_model.py` - NCFModel.load(), predict_rating()

### Secondary (MEDIUM confidence)
- PyTorch Documentation - Model loading and inference patterns
- MovieLens 1M Dataset format (movies.dat, ratings.dat)
- Current Django implementation: `django/mysite/connTest/views.py` - existing API patterns

### Tertiary (LOW confidence)
- WeChat Mini Program API consumption patterns (from CLAUDE.md)
- Strategy pattern implementation in Python (abc module)

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - Django and PyTorch versions verified in project
- Architecture: HIGH - Patterns from Django docs and existing codebase
- Pitfalls: MEDIUM - Based on common PyTorch/Django integration issues

**Research date:** 2026-03-22
**Valid until:** 30 days (stable Django/PyTorch versions)
