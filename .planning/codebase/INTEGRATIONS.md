# External Integrations

**Analysis Date:** 2026-03-21

## APIs & External Services

**WeChat Mini Program API:**
- **wx.request** - HTTP client for backend communication
  - Used in: `wechatdevs/pages/movies/movies.js`
  - Content-Type: `application/x-www-form-urlencoded`
  - Methods: GET, POST
  - No authentication tokens required (open endpoints)

**Django REST Endpoints:**
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/connTest/` | GET/POST | Basic connectivity test |
| `/connTest/get_rand_movies/` | GET | Get 5 random movies |
| `/connTest/get_this_movie/` | POST | Get specific movie details |
| `/connTest/post_st_movies/` | POST | Same-type movie recommendations |
| `/connTest/post_of_movies/` | POST | User-based collaborative recommendations |

**No Third-Party APIs Detected:**
- No payment gateways
- No external analytics
- No cloud services (AWS/Azure/GCP)
- No CDN integration
- No authentication providers (OAuth/SAML)

## Data Storage

**Databases:**
- **SQLite3** - Single-file database
  - Location: `django/mysite/db.sqlite3`
  - Engine: `django.db.backends.sqlite3`
  - Used for: Django admin, sessions, auth (minimal actual usage)
  - Note: `models.py` is empty - no ORM models defined

**File Storage:**
- **Local filesystem only**
- **MovieLens 1M Dataset**:
  - Location: `learning/ml-1m/`
  - `users.dat` - User demographics (6,040 users)
  - `movies.dat` - Movie metadata (3,883 movies)
  - `ratings.dat` - User ratings (1,000,209 ratings)
- **Preprocessed Data** (pickle format):
  - `preprocess.p` (120MB) - Preprocessed training data
  - `movie_matrics.p` (3MB) - Movie feature embeddings (200-dim)
  - `users_matrics.p` (5MB) - User feature embeddings (200-dim)
  - `params.p` (16 bytes) - Training parameters
- **TensorFlow Model Checkpoints**:
  - `save.data-00000-of-00001` (6.5MB)
  - `save.index` (3.6KB)
  - `save.meta` (648KB)

**Caching:**
- None detected
- Each request reloads pickle files (performance concern)
- No Redis, Memcached, or Django caching configured

## Authentication & Identity

**Auth Provider:**
- **None implemented**
- No user login system
- No session management for Mini Program users
- CSRF protection disabled (`CsrfViewMiddleware` commented out)

**Django Admin:**
- Available at `/admin/`
- Standard Django auth tables present (unused)

## Monitoring & Observability

**Error Tracking:**
- None detected
- No Sentry, Rollbar, or similar services
- Console logging in Mini Program only (`console.log`)

**Logs:**
- Django console output (development)
- Mini Program debug console

**Metrics:**
- None detected
- No Prometheus, Grafana, or CloudWatch

## CI/CD & Deployment

**Hosting:**
- Not configured
- Development server only (`127.0.0.1:8000`)
- No Docker, Kubernetes, or cloud deployment files

**CI Pipeline:**
- None detected
- No GitHub Actions, Travis CI, Jenkins, etc.

## Environment Configuration

**Required env vars:**
- **None defined** - No `.env` file detected
- SECRET_KEY hardcoded in settings.py (security concern)
- Database path hardcoded

**Secrets location:**
- Hardcoded in source code (security concern)

## Webhooks & Callbacks

**Incoming:**
- None

**Outgoing:**
- None

## Data Sources

**MovieLens 1M Dataset:**
- **Source:** GroupLens Research (University of Minnesota)
- **License:** Academic/research use only (non-commercial)
- **Citation Required:** Harper & Konstan, ACM TiiS 2015
- **Size:** 1 million ratings
- **Users:** 6,040
- **Movies:** 3,883 (approximate)
- **Time period:** 2000
- **Rating scale:** 1-5 stars (whole numbers only)

**Data Processing:**
- Original `.dat` files parsed with Pandas
- Preprocessed into pickle format
- Neural network trained to generate 200-dimensional embeddings
- Cosine similarity used for recommendations

---

*Integration audit: 2026-03-21*
