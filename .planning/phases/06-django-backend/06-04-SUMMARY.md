---
phase: 06-django-backend
plan: 04
type: summary
completed_at: "2026-03-22T14:36:42+08:00"
duration_seconds: 175
subsystem: Django Backend
requirements:
  - API-02
  - API-03
  - API-04
  - API-05
  - API-09
dependency_graph:
  requires:
    - 06-01
    - 06-02
    - 06-03
  provides:
    - Movie filtering and ranking APIs
    - NCF-based recommendation endpoints
  affects:
    - django/mysite/connTest/views.py
    - django/mysite/connTest/urls.py
    - django/mysite/connTest/recommender/__init__.py
tech_stack:
  added:
    - pandas (for ratings aggregation)
  patterns:
    - API Response Envelope
    - Pagination with Django Paginator
    - Lazy Module Loading
key_files:
  created: []
  modified:
    - path: django/mysite/connTest/views.py
      description: "Added new API views: movies_by_genre, popular_movies, top_rated_movies, movie_detail. Updated post_st_movies and post_of_movies to use NCF recommender."
    - path: django/mysite/connTest/urls.py
      description: "Added URL patterns for new movie API endpoints"
    - path: django/mysite/connTest/recommender/__init__.py
      description: "Implemented lazy loading for NCFRecommender to fix import issues during migrations"
decisions:
  - decision: NCF Recommender Lazy Loading
    context: "Import of NCFRecommender at module level caused ModuleNotFoundError for 'learning' package during Django migrations"
    decision: "Implement __getattr__ in __init__.py for lazy import of NCFRecommender"
    impact: "Migrations can now run without importing PyTorch and learning modules"
    alternatives:
      - "Move imports inside functions (more complex)"
      - "Add learning to PYTHONPATH (requires environment setup)"
---

# Phase 06 Plan 04: New API Endpoints Summary

**Phase:** 06-django-backend
**Plan:** 04
**Status:** Complete
**Duration:** ~3 minutes
**Completed:** 2026-03-22

## Objective

Implement new API endpoints for movie filtering and rankings, and migrate recommendation endpoints to use the NCF model instead of legacy pickle-based data.

## Deliverables

### 1. New Movie API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/movies/genre/<genre>/` | GET | Filter movies by genre (case-insensitive) with pagination |
| `/api/movies/top/popular/` | GET | Popular movies ranked by rating count |
| `/api/movies/top/rating/` | GET | Top-rated movies (min 50 ratings) sorted by average rating |
| `/api/movies/detail/<movie_id>/` | GET | Movie details with rating statistics and distribution |

### 2. Updated Recommendation Endpoints

| Endpoint | Method | Change |
|----------|--------|--------|
| `/post_st_movies/` | POST | Now uses NCF `recommend_similar_movies()` instead of pickle-based my_data |
| `/post_of_movies/` | POST | Now uses NCF `recommend_for_movie()` instead of pickle-based my_data |

Both endpoints maintain backward-compatible response format.

### 3. Standardized Response Format

All new endpoints use the standardized API envelope:

```json
{
  "success": true,
  "data": { ... },
  "error": null,
  "meta": { "page": 1, "limit": 20, "total": 100 }
}
```

## Key Features

### Movies by Genre
- Case-insensitive genre matching
- Pagination support (?page=1&limit=20)
- Returns 404 if genre not found

### Popular Movies
- Aggregates ratings from `ratings.dat` using pandas
- Ranks by rating count (most rated first)
- Includes `rating_count` in response

### Top Rated Movies
- Filters movies with at least 50 ratings
- Ranks by average rating descending
- Includes `avg_rating` and `rating_count` in response

### Movie Detail
- Full movie information with genres
- Rating statistics (avg, count, distribution)
- Rating distribution: counts for each star level (1-5)

## Technical Implementation

### Ratings Data Caching
```python
_ratings_df = None  # Process-level cache

def _get_ratings_df():
    global _ratings_df
    if _ratings_df is None:
        # Load from ratings.dat using pandas
        _ratings_df = pd.read_csv(...)
    return _ratings_df
```

### Lazy Module Loading Fix
To prevent import errors during migrations, NCFRecommender is now lazy-loaded:

```python
# recommender/__init__.py
_NCFRecommender = None

def __getattr__(name):
    if name == 'NCFRecommender':
        if _NCFRecommender is None:
            from .ncf_recommender import NCFRecommender
            _NCFRecommender = NCFRecommender
        return _NCFRecommender
```

## Verification

All URLs resolve correctly:
- `/connTest/api/movies/genre/Action/` -> movies_by_genre
- `/connTest/api/movies/top/popular/` -> popular_movies
- `/connTest/api/movies/top/rating/` -> top_rated_movies
- `/connTest/api/movies/detail/1/` -> movie_detail
- `/connTest/post_st_movies/` -> post_st_movies
- `/connTest/post_of_movies/` -> post_of_movies

Django system check passes with only pre-existing warnings.

## Deviations from Plan

### Deviation 1: Execution Order
**Issue:** The views.py and urls.py changes for plan 06-04 were committed as part of plan 06-05.

**Details:**
- The code changes were implemented in commit a3f0a5d (06-05 refactor)
- Plan 04 was supposed to be executed before Plan 05
- The lazy loading fix (recommender/__init__.py) was committed separately as 1d56680

**Impact:** None on functionality - all code changes are present and working.

**Resolution:** This SUMMARY.md documents the actual state after both commits.

## Commits

| Hash | Message | Files |
|------|---------|-------|
| a3f0a5d | refactor(06-05): additional API endpoints and code improvements | views.py, urls.py |
| 1d56680 | feat(06-04): add lazy loading for NCFRecommender to fix import issues | recommender/__init__.py |

## Next Steps

Plan 06-04 is complete. The API endpoints are ready for integration with the WeChat Mini Program frontend.

---

*Self-Check: All view functions present, all URLs resolve, Django check passes.*
