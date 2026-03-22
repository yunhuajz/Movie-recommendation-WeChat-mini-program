# Phase 6: Django Backend - Context

**Gathered:** 2026-03-22
**Status:** Ready for planning

<domain>
## Phase Boundary

Deploy the NCF model (selected as best from Phase 5) to Django backend with model abstraction layer, new API endpoints, and recommendation history tracking.

**Scope includes:**
- Model abstraction layer (Strategy Pattern) for unified recommender interface
- Global model cache at startup to avoid per-request loading
- New API endpoints: type filter, popular/rating rankings, movie details
- Recommendation history recording and querying
- Movie metadata import to Django models

**Scope excludes:**
- User authentication/login system (out of scope per PROJECT.md)
- Real-time recommendation updates (Phase 7+)
- Model retraining or online learning

</domain>

<decisions>
## Implementation Decisions

### Model Integration Strategy
- **Loading strategy:** Eager loading at Django app startup using AppConfig.ready()
- **Abstraction pattern:** Strategy pattern with Recommender interface, NCFRecommender implements predict(), recommend_for_movie(), recommend_similar_movies()
- **Model path:** Environment variable `NCF_MODEL_PATH` with fallback to `'models/ncf_model.pth'`
- **Prediction method:** Compute on-demand through model forward pass (no embedding caching)
- **Error handling:** Model load failures at startup should raise exception to fail fast

### API Response Format
- **Format:** Standardized envelope: `{ "success": boolean, "data": any, "error": string|null, "meta": object }`
- **Pagination:** Optional `?page=1&limit=20` parameters; default limit 20
- **Error handling:** HTTP status codes (400 for bad request, 404 for not found, 500 for server error)
- **Meta field:** Contains pagination info when applicable: `{ "page": 1, "limit": 20, "total": 3883 }`

### Recommendation History Schema
- **Granularity:** One row per recommended movie (not one row per recommendation request)
- **Model fields:**
  - `user_id` (CharField, 36 chars): Client-generated UUID from WeChat storage
  - `movie_id` (IntegerField): Recommended movie ID
  - `source_movie_id` (IntegerField): Movie that triggered recommendation
  - `model_name` (CharField, 20 chars): 'NCF' or future model names
  - `timestamp` (DateTimeField): When recommendation was made
- **User identification:** Client-generated UUID stored in WeChat local storage
- **Retention:** No retention limit (keep all history)
- **Query support:** Filter by user_id, order by timestamp desc

### Movie Metadata Access
- **Storage:** Import MovieLens movies.dat into Django models via data migration
- **Genre handling:** Many-to-many relationship: Movie <-> Genre
  - Genres table with name field
  - Movie model with title, year, genres (m2m)
- **Popular/rating rankings:** Compute on-demand via Django ORM aggregations
  - Popular: count of ratings per movie, descending
  - Rating: average rating per movie, descending, min 50 ratings
- **Data import:** Django data migration with RunPython
  - Runs automatically with `python manage.py migrate`
  - Parses movies.dat and creates Genre + Movie records

### Claude's Discretion
- Exact ORM query implementation details
- Model loading error messages
- Migration dependency ordering
- Genre name normalization (strip whitespace, handle case)

</decisions>

<specifics>
## Specific Ideas

- Strategy pattern allows easy model swapping if thesis requires demonstrating multiple models
- Envelope format makes frontend error handling consistent
- Many-to-many genres enable proper filtering (Action|Adventure matches 'Action' query)
- Data migration ensures clean deployment with zero manual steps

</specifics>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Model Implementation
- `learning/models/ncf_model.py` — NCF model with load(), predict_rating(), evaluate_ranking()
- `models/ncf_model.pth` — Trained model checkpoint

### Existing Django Code
- `django/mysite/connTest/views.py` — Current API views (reference for patterns)
- `django/mysite/connTest/models.py` — Empty models file (to be populated)
- `django/mysite/mysite/settings.py` — Django configuration
- `django/mysite/connTest/my_data.py` — Current pickle-based data access (legacy reference)

### Data Files
- `learning/ml-1m/movies.dat` — Movie metadata to import
- `learning/ml-1m/ratings.dat` — Rating data for ranking computations

### Requirements
- `.planning/REQUIREMENTS.md` — API-01~09 requirements
- `.planning/ROADMAP.md` — Phase 6 goal and deliverables

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `NCFModel.load()` classmethod for loading trained model
- `NCFModel.predict_rating()` for single prediction
- Django project structure already in place with connTest app

### Established Patterns
- Current views use simple JSON response via `json.dumps()` + `HttpResponse`
- CSRF disabled (suitable for WeChat Mini Program)
- Settings use `PROJECT_ROOT` for path resolution
- Current pickle-based approach reloads data on every request (anti-pattern to replace)

### Integration Points
- New recommender module: `django/mysite/connTest/recommender/`
- Model initialization: `connTest/apps.py` AppConfig.ready()
- API endpoints: `connTest/views.py` (extend existing)
- URL routing: `connTest/urls.py`

### Technical Notes
- NCF model uses torch, requires PyTorch in Django environment
- Movie ID to index mapping required (IDs not sequential)
- Global mean rating (3.58) available for cold start
- SQLite sufficient for thesis scale (6k users, 3.8k movies)

</code_context>

<deferred>
## Deferred Ideas

- Model ensemble (combine multiple models) — out of scope, NCF is best
- Real-time model updates — requires online learning infrastructure
- API rate limiting — can be added later if needed
- Cache backends (Redis) — SQLite is sufficient for thesis
- User authentication system — out of scope per PROJECT.md

</deferred>

---

*Phase: 06-django-backend*
*Context gathered: 2026-03-22*
