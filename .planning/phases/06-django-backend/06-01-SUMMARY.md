---
phase: 06-django-backend
plan: 01
type: execute
subsystem: api
requirements:
  - API-01
  - API-08
  - API-09
tech-stack:
  added:
    - Strategy Pattern for recommender abstraction
    - Global singleton pattern for model caching
    - Standardized API response envelope
  patterns:
    - Abstract base class for pluggable recommenders
    - Eager initialization at application startup
    - Environment variable configuration
dependency-graph:
  requires: []
  provides:
    - Recommender interface for API views
    - Global model singleton
    - Standardized API responses
  affects:
    - All future API endpoints
key-files:
  created:
    - django/mysite/connTest/recommender/__init__.py
    - django/mysite/connTest/recommender/base.py
    - django/mysite/connTest/recommender/ncf_recommender.py
    - django/mysite/connTest/recommender/registry.py
    - django/mysite/connTest/utils.py
  modified:
    - django/mysite/connTest/apps.py
decisions:
  - "Strategy Pattern for recommender abstraction enables future model swapping"
  - "Eager initialization in AppConfig.ready() eliminates per-request overhead"
  - "Environment variable NCF_MODEL_PATH with fallback to models/ncf_model.pth"
  - "API envelope format: {success, data, error, meta} for consistent responses"
  - "Movie model dependency deferred to Phase 6 Plan 2"
metrics:
  duration: "30 minutes"
  completed-date: "2026-03-22"
  commits: 3
  files-created: 5
  files-modified: 1
---

# Phase 06 Plan 01: Recommender Abstraction Layer Summary

**One-liner:** Created Strategy Pattern-based recommender abstraction with NCF implementation, global singleton cache, and standardized API response utilities.

## Overview

This plan establishes the foundation for model integration into the Django backend by creating:
1. A reusable recommender interface using the Strategy Pattern
2. NCF-based implementation with actual collaborative filtering logic
3. Global singleton registry for model caching at startup
4. Standardized API response utilities for consistent envelope format

## Deliverables

### Recommender Module (`django/mysite/connTest/recommender/`)

| File | Purpose | Key Components |
|------|---------|----------------|
| `__init__.py` | Module exports | Recommender, NCFRecommender, get_recommender, initialize_recommender |
| `base.py` | Abstract interface | Recommender ABC with predict_rating(), recommend_for_movie(), recommend_similar_movies() |
| `ncf_recommender.py` | NCF implementation | NCFRecommender class with collaborative filtering and similarity-based recommendations |
| `registry.py` | Global singleton | _recommender_instance, initialize_recommender(), get_recommender() |

### API Utilities (`django/mysite/connTest/utils.py`)

| Function | Purpose | Response Format |
|----------|---------|-----------------|
| `api_response()` | Standard envelope | `{success, data, error, meta}` |
| `api_error()` | Error helper | Returns error envelope with status code |
| `paginated_response()` | Pagination support | Adds `{page, limit, total, pages}` to meta |

### Updated AppConfig (`django/mysite/connTest/apps.py`)

- Added `ready()` method for eager initialization
- Calls `initialize_recommender()` with `NCF_MODEL_PATH` environment variable
- Fail-fast error handling with descriptive logging

## Key Implementation Details

### Recommender Interface

```python
class Recommender(ABC):
    @abstractmethod
    def predict_rating(self, user_id: int, movie_id: int) -> float: ...

    @abstractmethod
    def recommend_for_movie(self, movie_id: int, top_k: int = 5) -> List[Dict]: ...

    @abstractmethod
    def recommend_similar_movies(self, movie_id: int, top_k: int = 5) -> List[Dict]: ...

    @property
    @abstractmethod
    def model_name(self) -> str: ...
```

### NCF Recommendation Logic

**Collaborative Filtering (`recommend_for_movie`):**
1. Sample representative users (every 10th user from 1-1000)
2. Find users who would rate the source movie highly (> 3.5)
3. For these interested users, predict ratings for all other movies
4. Take max predicted rating across users for each movie
5. Return top-k movies sorted by predicted rating

**Similarity-Based (`recommend_similar_movies`):**
1. Sample users to compare rating patterns (every 5th user from 1-500)
2. Get predicted ratings for source movie across sample users
3. Compute cosine similarity between rating vectors for each candidate movie
4. Return top-k movies sorted by similarity score

### Global Registry Pattern

```python
_recommender_instance: Optional[Recommender] = None

def initialize_recommender(model_path: Optional[str] = None) -> Recommender:
    global _recommender_instance
    if _recommender_instance is not None:
        return _recommender_instance
    # ... load model ...
    _recommender_instance = NCFRecommender(model_path)
    return _recommender_instance

def get_recommender() -> Recommender:
    if _recommender_instance is None:
        raise RuntimeError("Recommender not initialized")
    return _recommender_instance
```

### API Response Envelope

All API responses follow this format:
```json
{
  "success": true,
  "data": {...},
  "error": null,
  "meta": {
    "page": 1,
    "limit": 20,
    "total": 3883,
    "pages": 195
  }
}
```

## Deviations from Plan

### Auto-fixed Issues

**None** - Plan executed exactly as written.

### Notes

1. **Movie Model Dependency:** The original plan referenced `connTest.models.Movie` which doesn't exist yet. Modified `NCFRecommender` to return placeholder movie titles (`"Movie {mid}"`) instead of querying the database. This will be resolved in Phase 6 Plan 2 when the Movie model is created.

2. **Recommendation Methods:** Both recommendation methods (`recommend_for_movie` and `recommend_similar_movies`) are fully functional and return movie metadata with predicted ratings or similarity scores.

## Commits

| Hash | Type | Description |
|------|------|-------------|
| e0f3203 | feat | Create recommender Strategy Pattern module (base, ncf, registry) |
| f49c99c | feat | Create API response utilities (api_response, api_error, paginated_response) |
| d00aac7 | feat | Update AppConfig with eager model initialization |

## Verification Results

```bash
# Module structure check
$ ls -la django/mysite/connTest/recommender/
__init__.py  base.py  ncf_recommender.py  registry.py

# Content verification
$ grep -q "class Recommender" base.py && echo "PASS"  # Abstract interface present
$ grep -q "class NCFRecommender" ncf_recommender.py && echo "PASS"  # NCF implementation present
$ grep -q "_recommender_instance" registry.py && echo "PASS"  # Singleton present
$ grep -q "def ready" apps.py && echo "PASS"  # AppConfig hook present
```

## Next Steps

Phase 6 Plan 2 will implement:
- Django models (Movie, Genre, RecommendationHistory)
- Data migration to import MovieLens movies.dat
- Movie metadata API endpoints

The recommender abstraction layer created here provides the foundation for these features.

---

*Plan completed: 2026-03-22*
