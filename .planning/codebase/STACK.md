# Technology Stack

**Analysis Date:** 2026-03-21

## Languages

**Primary:**
- **Python 3.10** - Backend API, machine learning model training, recommendation algorithms
- **JavaScript** - WeChat Mini Program frontend logic
- **WXML** - WeChat Mini Program markup (similar to HTML)
- **WXSS** - WeChat Mini Program styling (similar to CSS)

**Secondary:**
- **SQL** - SQLite database queries (via Django ORM)

## Runtime

**Backend Environment:**
- **Python 3.10** with virtual environment (`.venv/`)
- **Django 2.2** - Web framework
- **Development Server** - `python manage.py runserver` (port 8000)

**Frontend Environment:**
- **WeChat Mini Program Runtime** - Native WeChat client runtime
- **WEUI Components** - v0.2.0 (UI component library)

**Package Manager:**
- **pip** - Python package management
- **No lockfile detected** - No requirements.txt or Pipfile found

## Frameworks

**Core:**
- **Django 2.2** - Python web framework for REST API
  - Location: `django/mysite/`
  - Uses function-based views (not class-based)
  - CSRF middleware disabled for Mini Program compatibility
- **TensorFlow 1.x** - Deep learning framework for neural network model
  - Uses `tf.placeholder`, `tf.Session` (TF 1.x API)
  - Model saved in checkpoint format (`save.data`, `save.index`, `save.meta`)
- **scikit-learn** - `train_test_split` for model training data splitting

**Data Science:**
- **NumPy** - Matrix operations and numerical computing
- **Pandas** - Data manipulation and preprocessing
- **pickle** - Python object serialization for model/data persistence

**Frontend:**
- **WeChat Mini Program Framework** - Native Mini Program development
  - Uses `wx.request` for HTTP API calls
  - Component-based architecture with `.js`, `.wxml`, `.wxss` files

## Key Dependencies

**Critical Backend:**
- **Django 2.2** - Web framework
- **TensorFlow 1.x** - Neural network training and inference
- **NumPy** - Matrix similarity calculations in recommendation engine
- **Pandas** - MovieLens dataset preprocessing

**Frontend:**
- **WEUI** - v0.2.0 - WeChat's official UI component library

**Development:**
- **Jupyter Notebook** - Model training and experimentation (`Final.ipynb`)

## Configuration

**Django Settings:**
- File: `django/mysite/mysite/settings.py`
- Database: SQLite3 (`db.sqlite3`)
- Debug: `False` (production mode)
- `ALLOWED_HOSTS = ['*']` - Open access (security concern)
- SECRET_KEY: Hardcoded (security concern)
- CSRF: Disabled (`CsrfViewMiddleware` commented out)
- Custom setting: `PROJECT_ROOT` for pickle file loading

**WeChat Mini Program:**
- File: `wechatdevs/app.json`
- API Base URL: `http://127.0.0.1:8000/connTest` (hardcoded in `movies.js`)
- TabBar: Movies and Mine tabs
- Style: v2

**Model Configuration:**
- Embedding dimension: 200
- Users: 6,040
- Movies: 3,883
- Feature dimensions defined in `Final.ipynb`:
  - `embed_dim = 32`
  - `sentences_size = 15`
  - `filter_num = 8`

## Platform Requirements

**Development:**
- Python 3.10+
- Django 2.2
- TensorFlow 1.x compatible environment
- WeChat Developer Tools (for Mini Program)

**Production Deployment Notes:**
- SQLite not suitable for high concurrency
- HTTP endpoint (not HTTPS) - WeChat requires HTTPS in production
- Large pickle files (~120MB `preprocess.p`) loaded on each request
- No caching mechanism implemented
- Model files total ~7MB (checkpoint format)

---

*Stack analysis: 2026-03-21*
