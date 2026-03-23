# Codebase Structure

**Analysis Date:** 2026-03-21

## Directory Layout

```
YTCL1003-movierecommend/
├── .claude/                          # Claude configuration
│   └── ...
├── .planning/                        # Planning documents
│   └── codebase/                     # Generated architecture docs
├── wechatdevs/                       # WeChat Mini Program (Frontend)
│   ├── app.js                        # Mini Program entry
│   ├── app.json                      # Page configuration
│   ├── app.wxss                      # Global styles
│   ├── sitemap.json                  # Sitemap configuration
│   ├── icon/                         # TabBar icons
│   ├── pages/                        # Mini Program pages
│   │   ├── index/                    # User profile page
│   │   ├── logs/                     # System logs page
│   │   └── movies/                   # Main recommendation page
│   ├── utils/                        # Utility functions
│   │   └── util.js                   # Date/time formatting
│   └── weui-miniprogram/             # WeUI component library
│       ├── actionsheet/
│       ├── badge/
│       ├── cell/
│       ├── dialog/
│       ├── form/
│       └── ... (UI components)
├── django/                           # Django Backend
│   └── mysite/                       # Django project root
│       ├── manage.py                 # Django CLI entry
│       ├── db.sqlite3                # SQLite database
│       ├── mysite/                   # Project configuration
│       │   ├── __init__.py
│       │   ├── settings.py           # Django settings
│       │   ├── urls.py               # Root URL routing
│       │   └── wsgi.py               # WSGI entry
│       └── connTest/                 # Recommendation app
│           ├── __init__.py
│           ├── admin.py              # Django admin config
│           ├── apps.py               # App configuration
│           ├── models.py             # ORM models (empty)
│           ├── urls.py               # App URL routing
│           ├── views.py              # API view controllers
│           ├── my_data.py            # ML recommendation logic
│           ├── migrations/           # Database migrations
│           └── templates/            # HTML templates (unused)
└── learning/                         # ML Training & Artifacts
    ├── Final.ipynb                   # Jupyter notebook (training)
    ├── preprocess.p                  # Preprocessed data (120MB)
    ├── movie_matrics.p               # Movie embeddings (3MB)
    ├── users_matrics.p               # User embeddings (5MB)
    ├── params.p                      # Model parameters
    ├── save.data-00000-of-00001      # TensorFlow checkpoint
    ├── save.index                    # TensorFlow index
    ├── save.meta                     # TensorFlow metadata
    ├── checkpoint                    # Checkpoint reference
    ├── ml-1m/                        # MovieLens dataset
    │   ├── movies.dat                # Movie metadata
    │   ├── ratings.dat               # User ratings
    │   ├── users.dat                 # User demographics
    │   └── README                    # Dataset documentation
    ├── ml-1m.zip                     # Dataset archive
    └── runs/                         # TensorBoard logs
        └── 1588070745/
            └── summaries/
                ├── train/
                └── inference/
```

## Directory Purposes

### `wechatdevs/`
- **Purpose:** WeChat Mini Program frontend code
- **Contains:** Page logic (.js), templates (.wxml), styles (.wxss), UI components
- **Key files:** `app.js`, `pages/movies/movies.js`, `app.json`

### `wechatdevs/pages/`
- **Purpose:** Mini Program page modules
- **Structure:** Each page has 4 files: `.js`, `.json`, `.wxml`, `.wxss`
- **Key pages:** `movies/` (main), `index/` (profile), `logs/` (diagnostics)

### `wechatdevs/weui-miniprogram/`
- **Purpose:** WeChat UI component library
- **Contains:** Reusable UI components (dialog, form, badge, etc.)
- **Usage:** Imported and used across Mini Program pages

### `django/mysite/`
- **Purpose:** Django project configuration
- **Contains:** Settings, URL routing, WSGI configuration
- **Key files:** `settings.py`, `urls.py`, `wsgi.py`

### `django/mysite/connTest/`
- **Purpose:** Django app containing recommendation API
- **Contains:** Views, URL routing, ML logic
- **Key files:** `views.py`, `my_data.py`, `urls.py`

### `learning/`
- **Purpose:** ML training artifacts and dataset
- **Contains:** Jupyter notebook, pickle files, TensorFlow checkpoints, raw data
- **Generated files:** `.p` pickle files (not committed, large binaries)

### `learning/ml-1m/`
- **Purpose:** MovieLens 1M dataset
- **Contains:** Raw data files (movies.dat, ratings.dat, users.dat)
- **Size:** ~6MB compressed, ~100MB+ when processed

### `learning/runs/`
- **Purpose:** TensorBoard training logs
- **Contains:** Event files for visualization
- **Generated:** During model training in Jupyter notebook

## Key File Locations

### Entry Points
| Purpose | File | Description |
|---------|------|-------------|
| Mini Program Entry | `wechatdevs/app.js` | App initialization |
| Mini Program Config | `wechatdevs/app.json` | Pages, window, tabBar |
| Django Server | `django/mysite/manage.py` | CLI and dev server |
| WSGI Entry | `django/mysite/mysite/wsgi.py` | Production server |

### Configuration
| Purpose | File | Description |
|---------|------|-------------|
| Django Settings | `django/mysite/mysite/settings.py` | Database, middleware, apps |
| Root URLs | `django/mysite/mysite/urls.py` | URL routing |
| App URLs | `django/mysite/connTest/urls.py` | API endpoints |

### Core Logic
| Purpose | File | Description |
|---------|------|-------------|
| API Views | `django/mysite/connTest/views.py` | HTTP request handlers |
| Recommendation | `django/mysite/connTest/my_data.py` | ML algorithms |
| Frontend Logic | `wechatdevs/pages/movies/movies.js` | UI interactions |
| Model Training | `learning/Final.ipynb` | Neural network training |

### Data Files
| Purpose | File | Size | Description |
|---------|------|------|-------------|
| Preprocessed | `learning/preprocess.p` | 120MB | Raw data + mappings |
| Movie Features | `learning/movie_matrics.p` | 3MB | 3883x200 matrix |
| User Features | `learning/users_matrics.p` | 5MB | 6040x200 matrix |
| Model Checkpoint | `learning/save.*` | ~6MB | TensorFlow weights |

### Frontend Pages
| Page | Location | Purpose |
|------|----------|---------|
| Movies | `wechatdevs/pages/movies/` | Main recommendation UI |
| Profile | `wechatdevs/pages/index/` | User info display |
| Logs | `wechatdevs/pages/logs/` | Debug info |

## Naming Conventions

### Files
- **Mini Program:** `kebab-case.js` (e.g., `movies.js`, `util.js`)
- **Django Python:** `snake_case.py` (e.g., `my_data.py`, `settings.py`)
- **Pickle Data:** `snake_case.p` (e.g., `preprocess.p`, `movie_matrics.p`)
- **Jupyter:** `PascalCase.ipynb` (e.g., `Final.ipynb`)
- **WeUI Components:** `kebab-case/` directories

### Directories
- **Mini Program:** `kebab-case/` (e.g., `weui-miniprogram/`, `movies/`)
- **Django:** `snake_case/` (e.g., `connTest/`)
- **ML Artifacts:** `kebab-case/` or descriptive (e.g., `ml-1m/`, `runs/`)

### Variables (Observed Patterns)
- **Python:** `snake_case` (e.g., `movie_matrics`, `users_matrics`)
- **JavaScript:** `camelCase` (e.g., `movie_id`, `recommend_mode`)
- **Constants:** Hardcoded magic numbers (e.g., `3883`, `6040`, `200`)

## Where to Add New Code

### New API Endpoint
1. Add URL pattern in `django/mysite/connTest/urls.py`
2. Add view function in `django/mysite/connTest/views.py`
3. Add ML logic in `django/mysite/connTest/my_data.py` if needed

### New Mini Program Page
1. Create directory in `wechatdevs/pages/{page-name}/`
2. Add 4 files: `{page-name}.js`, `.json`, `.wxml`, `.wxss`
3. Register page in `wechatdevs/app.json` pages array

### New Recommendation Algorithm
1. Add function in `django/mysite/connTest/my_data.py`
2. Follow pattern: accept `PROJECT_ROOT` and parameters
3. Load pickle files, perform calculations, return results
4. Add view wrapper in `views.py`
5. Add URL route in `urls.py`
6. Add Mini Program handler in `pages/movies/movies.js`

### New ML Model Training
1. Create new `.ipynb` notebook in `learning/`
2. Save generated embeddings as `.p` files
3. Update `my_data.py` to load new files

### Utility Functions
- **Frontend:** Add to `wechatdevs/utils/util.js`
- **Backend:** Create new module in `django/mysite/connTest/` or add to `my_data.py`

## Special Directories

### `.venv/` (in django/mysite/)
- **Purpose:** Python virtual environment
- **Generated:** Yes (by user)
- **Committed:** No (should be in .gitignore)

### `__pycache__/`
- **Purpose:** Python bytecode cache
- **Generated:** Yes (by Python)
- **Committed:** No (should be in .gitignore)

### `.ipynb_checkpoints/`
- **Purpose:** Jupyter notebook autosave
- **Generated:** Yes (by Jupyter)
- **Committed:** No (should be in .gitignore)

### `migrations/`
- **Purpose:** Django database migrations
- **Generated:** Partially (by Django)
- **Committed:** Typically yes (for version control), but currently empty

### `weui-miniprogram/`
- **Purpose:** Third-party UI component library
- **Generated:** No (copied from WeUI project)
- **Committed:** Yes
- **Note:** Standard WeChat UI components, not custom code

---

*Structure analysis: 2026-03-21*
