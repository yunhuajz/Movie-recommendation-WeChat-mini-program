# Codebase Concerns

**Analysis Date:** 2026-03-21

**Project:** YTCL1003 Movie Recommendation System

---

## Critical Security Vulnerabilities

### Hardcoded SECRET_KEY
- **File:** `django/mysite/mysite/settings.py:23`
- **Issue:** Django SECRET_KEY is hardcoded in source code
- **Impact:** Session hijacking, cookie forgery, authentication bypass
- **Fix approach:** Move to environment variable
```python
# WRONG (current)
SECRET_KEY = 's1%)i1d743#53us(eeth5opsj#@rvzdu^uksql-_ixe)2_ilw^'

# CORRECT
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')
```

### CSRF Protection Disabled
- **File:** `django/mysite/mysite/settings.py:47`
- **Issue:** CSRF middleware is commented out
- **Impact:** Cross-site request forgery attacks possible
- **Current:** `# 'django.middleware.csrf.CsrfViewMiddleware',`
- **Fix approach:** Enable CSRF and use `@csrf_exempt` decorator only where necessary

### Open ALLOWED_HOSTS
- **File:** `django/mysite/mysite/settings.py:28`
- **Issue:** `ALLOWED_HOSTS = ['*']` allows any host
- **Impact:** HTTP Host header attacks, cache poisoning
- **Fix approach:** Set to specific domains
```python
ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'your-domain.com']
```

### No Input Validation
- **Files:** `django/mysite/connTest/views.py`
- **Issue:** No validation on POST parameters
- **Impact:** Injection attacks, unexpected errors
- **Example vulnerability:**
```python
# In views.py:40-41
movie_id = request.POST['movie_id']  # KeyError if missing
movie_id = int(movie_id)  # ValueError if not integer
```

---

## Performance Bottlenecks

### Repeated Pickle File Loading
- **Files:** `django/mysite/connTest/my_data.py`
- **Issue:** Every function reloads 120MB pickle file from disk
- **Impact:** Severe latency on every API request (100-500ms added)
- **Affected functions:**
  - `get_random_movies()`
  - `get_a_movie()`
  - `recommend_same_type_movie()`
  - `recommend_other_favorite_movie()`
- **Current code pattern:**
```python
def get_random_movies(PROJECT_ROOT):
    title_count, title_set, genres2int, features, targets_values, ratings, users, movies, data, movies_orig, users_orig = pickle.load(open(os.path.join(PROJECT_ROOT,'preprocess.p'), mode='rb'))
    # ... rest of function
```
- **Fix approach:** Global singleton pattern or Django app initialization
```python
# Load once at module level
_data_cache = None

def _load_data():
    global _data_cache
    if _data_cache is None:
        _data_cache = pickle.load(open(...))
    return _data_cache
```

### No Caching Layer
- **Impact:** Redundant computation on identical requests
- **Current:** Every request recalculates matrix operations
- **Recommendation:** Add Redis/memcached for:
  - Random movie results (cache 5 minutes)
  - Same-type recommendations (cache 1 hour)
  - User favorites recommendations (cache 1 hour)

### SQLite in Production
- **File:** `django/mysite/mysite/settings.py:79-84`
- **Issue:** SQLite database not suitable for concurrent requests
- **Impact:** Database locking, slow performance under load
- **Current:**
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR, 'db.sqlite3'),
    }
}
```
- **Fix approach:** Migrate to PostgreSQL or MySQL

### Large Model Files
- **Files:** `learning/preprocess.p` (120MB), `learning/save.data-*` (6.5MB)
- **Issue:** Large files committed to repo, slow deployment
- **Impact:** Git bloat, slow CI/CD, deployment failures
- **Fix approach:** Use Git LFS or external storage (S3)

---

## Code Quality Issues

### Magic Numbers
- **File:** `django/mysite/connTest/my_data.py`
- **Issue:** Hardcoded constants without context
- **Locations:**
  - Line 9: `random.randint(0,3833)` - movie count (should be dynamic)
  - Line 32: `reshape(3883,1)` - matrix dimension
  - Line 35: `reshape([1, 200])` - embedding dimension
  - Line 47: `np.random.choice(3883, 1, p=p)` - movie count
  - Line 67: `reshape(6040,1)` - user count
- **Fix approach:** Define constants at module level
```python
MOVIE_COUNT = 3883
USER_COUNT = 6040
EMBEDDING_DIM = 200
TOP_K_DEFAULT = 20
RECOMMEND_COUNT = 5
```

### Code Duplication
- **File:** `django/mysite/connTest/my_data.py`
- **Issue:** Identical pickle loading in every function
- **Lines:** 8, 13, 20, 53
- **Violation:** DRY principle - same 120MB load repeated

### Missing Error Handling
- **Files:** All view functions
- **Issue:** No try/except blocks, no graceful error responses
- **Impact:** 500 errors exposed to client
- **Current:**
```python
def get_this_movie(request):
    movie_id = request.POST['movie_id']  # KeyError
    movie_id = int(movie_id)  # ValueError
    this_movie_data = my_data.get_a_movie(settings.PROJECT_ROOT,movie_id)
    # KeyError if movie_id not found
```
- **Fix approach:** Wrap in try/except, return proper HTTP status codes

### Empty models.py
- **File:** `django/mysite/connTest/models.py`
- **Issue:** Django ORM not utilized
- **Impact:** No database migrations, no admin interface benefits
- **Fix approach:** Create models for movies, users, ratings

### No Type Annotations
- **Files:** All Python files
- **Issue:** No type hints for function parameters/returns
- **Impact:** Harder to maintain, no IDE assistance
- **Fix approach:** Add type hints
```python
def get_a_movie(PROJECT_ROOT: str, movie_id: int) -> np.ndarray:
    ...
```

---

## Technical Debt

### Outdated TensorFlow Version
- **File:** `learning/Final.ipynb`
- **Issue:** Uses TensorFlow 1.x syntax (`tf.placeholder`, `tf.Session`)
- **Impact:** Deprecated APIs, compatibility issues, security risks
- **Warning messages:**
  - `checkpoint_exists is deprecated`
  - `keep_dims` is deprecated
- **Fix approach:** Migrate to TensorFlow 2.x or PyTorch

### Jupyter Notebook in Production Path
- **File:** `learning/Final.ipynb`
- **Issue:** Training code mixed with inference logic
- **Impact:** Hard to maintain, non-reproducible deployments
- **Fix approach:** Extract reusable Python modules

### Deprecated API Usage
- **File:** `learning/Final.ipynb`
- **Issue:** `tf.contrib.layers.fully_connected` deprecated
- **Impact:** Will break in future TensorFlow versions

### Hardcoded File Paths
- **File:** `learning/Final.ipynb`
- **Issue:** Relative paths like `'./ml-1m/users.dat'`
- **Impact:** Brittle, breaks if run from different directory
- **Fix approach:** Use `pathlib` or `os.path.join` with BASE_DIR

---

## Frontend Issues

### HTTP Instead of HTTPS
- **File:** `wechatdevs/pages/movies/movies.js:2`
- **Issue:** `const API_BASE_URL = 'http://127.0.0.1:8000/connTest'`
- **Impact:** WeChat Mini Program requires HTTPS in production
- **Additional issue:** Hardcoded localhost
- **Fix approach:** Use environment-based configuration

### No Error Handling in Frontend
- **File:** `wechatdevs/pages/movies/movies.js`
- **Issue:** No `fail` callback in wx.request
- **Impact:** Silent failures, poor user experience
- **Current:**
```javascript
wx.request({
  url: API_BASE_URL + '/post_st_movies/',
  success(res) { ... },
  // No fail handler
})
```

### Missing Input Validation
- **File:** `wechatdevs/pages/movies/movies.js`
- **Issue:** No check for `movie_id` existence before POST

---

## Test Coverage Gaps

### No Unit Tests
- **Project-wide:** Zero test files found
- **Impact:** No safety net for refactoring
- **Risk:** Bugs introduced without detection

### No Integration Tests
- **Missing:** API endpoint testing
- **Risk:** API contracts break silently

### No Model Tests
- **Missing:** Recommendation algorithm validation
- **Risk:** Model quality degrades unnoticed

---

## Deployment Concerns

### DEBUG=False Without Proper Logging
- **File:** `django/mysite/mysite/settings.py:26`
- **Issue:** Production mode with no error logging configured
- **Impact:** Silent failures, difficult debugging

### No Rate Limiting
- **Impact:** API vulnerable to abuse
- **Fix approach:** Add Django Ratelimit or nginx rate limiting

### No Request Size Limits
- **Impact:** Potential DoS via large requests
- **Fix approach:** Configure in Django or reverse proxy

### Missing Security Headers
- **Issue:** No CSP, HSTS, X-Frame-Options configuration
- **Files to modify:** `settings.py` MIDDLEWARE and settings

---

## Data Integrity Risks

### Pickle Deserialization
- **Files:** `django/mysite/connTest/my_data.py`
- **Issue:** `pickle.load()` on untrusted data can execute arbitrary code
- **Current:**
```python
pickle.load(open(os.path.join(PROJECT_ROOT,'preprocess.p'), mode='rb'))
```
- **Risk:** If pickle files are compromised, attacker can execute code
- **Mitigation:** Verify file integrity, use safer formats (joblib, npz)

### No Data Versioning
- **Issue:** Pickle files have no version metadata
- **Impact:** Model/data mismatch errors

---

## Architecture Smells

### Tight Coupling
- **Issue:** Views directly call data loading functions
- **Impact:** Hard to test, hard to swap implementations
- **Fix approach:** Use repository pattern, dependency injection

### Missing Service Layer
- **Issue:** Business logic in views
- **Fix approach:** Extract service layer for recommendation logic

### Global State Risk
- **File:** `django/mysite/connTest/my_data.py`
- **Issue:** Functions depend on PROJECT_ROOT parameter passed from views
- **Better approach:** Django settings or singleton configuration

---

## Recommendations Priority

### Immediate (Critical)
1. Move SECRET_KEY to environment variable
2. Enable CSRF protection
3. Restrict ALLOWED_HOSTS
4. Add input validation to all API endpoints
5. Implement global data loading (cache pickle files)

### Short-term (High)
1. Add error handling to all functions
2. Replace magic numbers with constants
3. Add basic logging
4. Configure HTTPS for production
5. Add simple rate limiting

### Medium-term (Medium)
1. Migrate to PostgreSQL
2. Add Redis caching layer
3. Create Django models
4. Add type annotations
5. Write unit tests (aim for 80% coverage)

### Long-term (Low)
1. Migrate to TensorFlow 2.x
2. Refactor to service layer architecture
3. Implement proper CI/CD
4. Add comprehensive monitoring

---

*Concerns audit: 2026-03-21*
