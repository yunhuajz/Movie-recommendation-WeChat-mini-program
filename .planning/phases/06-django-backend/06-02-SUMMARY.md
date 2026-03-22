---
phase: 06-django-backend
plan: 02
subsystem: Django Backend
phase_name: Django Backend Integration
tags: [django, models, database, orm]
date_created: 2026-03-22
date_completed: 2026-03-22
---

# Phase 06 Plan 02: Django Models Summary

**Objective:** Create Django models for Movie metadata, Genre classification, and RecommendationHistory tracking.

## Completed Tasks

| Task | Description | Commit | Files |
|------|-------------|--------|-------|
| 1 | Create Django models (Movie, Genre, RecommendationHistory) | bdc8019 | `django/mysite/connTest/models.py` |
| 2 | Create initial Django migration | 2601924 | `django/mysite/connTest/migrations/0001_initial.py` |
| 3 | Add migration support flag to AppConfig | a3dfbf6 | `django/mysite/connTest/apps.py` |

## Key Deliverables

### Models Created

1. **Genre Model**
   - `name` field (CharField, max_length=50, unique=True)
   - `to_dict()` method for JSON serialization
   - Ordered by name

2. **Movie Model**
   - `movie_id` field (IntegerField, primary_key=True)
   - `title` field (CharField, max_length=200)
   - `year` field (IntegerField, null=True, blank=True)
   - Many-to-many relationship with Genre via `genres` field
   - Index on `year` field for efficient filtering
   - `to_dict()` method with optional genre inclusion

3. **RecommendationHistory Model**
   - `user_id` field (CharField, max_length=36, db_index=True)
   - `movie_id` field (IntegerField)
   - `source_movie_id` field (IntegerField)
   - `model_name` field (CharField, max_length=20)
   - `timestamp` field (DateTimeField, default=timezone.now, db_index=True)
   - Indexes: user_id+timestamp, movie_id, source_movie_id
   - `to_dict()` method with optional movie data inclusion
   - Class methods: `get_user_history()`, `record_recommendation()`

### Database Schema

```sql
-- Genre Table
CREATE TABLE connTest_genre (
    id INTEGER PRIMARY KEY,
    name VARCHAR(50) UNIQUE
);

-- Movie Table
CREATE TABLE connTest_movie (
    movie_id INTEGER PRIMARY KEY,
    title VARCHAR(200),
    year INTEGER NULL
);
CREATE INDEX connTest_mo_year_787e3c_idx ON connTest_movie(year);

-- Movie-Genre Many-to-Many
CREATE TABLE connTest_movie_genres (
    id INTEGER PRIMARY KEY,
    movie_id INTEGER,
    genre_id INTEGER,
    UNIQUE(movie_id, genre_id)
);

-- RecommendationHistory Table
CREATE TABLE connTest_recommendationhistory (
    id INTEGER PRIMARY KEY,
    user_id VARCHAR(36),
    movie_id INTEGER,
    source_movie_id INTEGER,
    model_name VARCHAR(20),
    timestamp DATETIME
);
CREATE INDEX connTest_re_user_id_655acd_idx ON connTest_recommendationhistory(user_id, timestamp DESC);
CREATE INDEX connTest_re_movie_i_214ae4_idx ON connTest_recommendationhistory(movie_id);
CREATE INDEX connTest_re_source__4455c7_idx ON connTest_recommendationhistory(source_movie_id);
```

## Deviations from Plan

### Auto-fixed Issue: Migration Environment Setup

**Found during:** Task 2

**Issue:** Django migrations failed because:
1. Virtual environment was created on a different machine (macOS paths hardcoded)
2. Recommender initialization in `AppConfig.ready()` tried to import `learning` module before migrations could complete

**Fix:**
1. Installed Django globally for migration execution
2. Added `DJANGO_SKIP_RECOMMENDER_INIT` environment variable to `apps.py`
3. Migration commands now run as: `DJANGO_SKIP_RECOMMENDER_INIT=1 python manage.py migrate`

**Files modified:** `django/mysite/connTest/apps.py`

## Implementation Notes

### Model Design Decisions

1. **Movie primary key:** Used `movie_id` (MovieLens ID) instead of auto-increment to maintain consistency with recommendation model outputs.

2. **Genre many-to-many:** Movies can have multiple genres (e.g., "Action|Adventure|Sci-Fi"), and genres apply to many movies.

3. **RecommendationHistory.user_id:** Uses CharField(36) to store UUIDs from client-side (WeChat localStorage) rather than Django User model, since authentication is handled client-side.

4. **Indexes:** Added database indexes on frequently queried fields:
   - `user_id` + `timestamp` for history queries
   - `movie_id` for recommendation lookups
   - `year` for year-based filtering

### Migration Execution

```bash
cd django/mysite
DJANGO_SKIP_RECOMMENDER_INIT=1 python manage.py makemigrations connTest --name=initial
DJANGO_SKIP_RECOMMENDER_INIT=1 python manage.py migrate connTest
```

## Requirements Met

| Requirement | Status | Notes |
|-------------|--------|-------|
| API-06 | Complete | RecommendationHistory model with all required fields |
| API-07 | Complete | RecommendationHistory supports user history queries via `get_user_history()` |

## Self-Check

**PASSED**

- [x] `django/mysite/connTest/models.py` exists with 176 lines
- [x] `django/mysite/connTest/migrations/0001_initial.py` exists with 59 lines
- [x] All three models (Genre, Movie, RecommendationHistory) defined
- [x] Migration applied successfully to SQLite
- [x] Database indexes created for performance
- [x] All models have `to_dict()` methods for API serialization

---

*Generated: 2026-03-22*
