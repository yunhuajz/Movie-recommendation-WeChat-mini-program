# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Movie recommendation system with WeChat Mini-Program frontend, Django REST API backend, and PyTorch neural recommendation models (NCF, LightGCN) trained on MovieLens 1M dataset.

## Common Commands

### Run Django Development Server
```bash
# Start server on port 8080 (recommended - handles port conflicts automatically)
python run_server.py

# Or manually
python django/mysite/manage.py runserver 0.0.0.0:8080
```

### Database Operations
```bash
cd django/mysite

# Run migrations
python manage.py migrate

# Import MovieLens data (optional - db.sqlite3 is pre-populated)
python manage.py shell
>>> from connTest.management.commands.import_movielens import Command
>>> cmd = Command()
>>> cmd.handle()
```

### ML Model Training
```bash
cd learning

# Train NCF model
python train_ncf.py

# Train LightGCN model
python train_lightgcn.py

# Compare models
python compare_models.py
```

### Server Management
```bash
# Stop server if port 8080 is occupied
python stop_server.py
```

## Architecture

### Three-Tier Architecture

```
WeChat Mini-Program  <--HTTP-->  Django REST API  <--Python import-->  ML Models
(wechatdevs/)                    (django/mysite/)                       (learning/)
```

### Key Components

**Frontend (WeChat Mini-Program)**
- Location: `wechatdevs/`
- Entry: `app.js` - configures `apiBaseUrl` and generates client UUID
- Pages: `pages/movies/` (home), `pages/rank/` (leaderboard), `pages/history/` (recommendations), `pages/detail/` (movie details)
- Client UUID stored in WeChat local storage for recommendation history

**Backend (Django)**
- Location: `django/mysite/`
- Main app: `connTest/` - contains all API endpoints
- Models: `Movie`, `Genre`, `RecommendationHistory` (see `connTest/models.py`)
- Recommender: Singleton pattern via `connTest/recommender/registry.py`

**ML Models**
- Location: `learning/`
- NCF: Neural Collaborative Filtering with NeuMF architecture (`models/ncf_model.py`)
- LightGCN: Light Graph Convolutional Network (`models/lightgcn_model.py`)
- Data loader: `data/data_loader.py` handles MovieLens 1M format
- Saved models: `models/ncf_model.pth`, `models/lightgcn_model.pth`

### API Endpoints

Legacy endpoints (backward compatible):
- `GET /connTest/get_rand_movies/` - 5 random movies
- `POST /connTest/post_st_movies/` - same-type recommendations (NCF)
- `POST /connTest/post_of_movies/` - user-based recommendations (NCF)

New REST endpoints:
- `GET /connTest/api/movies/genre/<genre>/` - filter by genre
- `GET /connTest/api/movies/top/popular/` - popular movies by rating count
- `GET /connTest/api/movies/top/rating/` - top-rated movies (min 50 ratings)
- `GET /connTest/api/movies/detail/<id>/` - movie details with rating stats
- `POST /connTest/api/recommend/record/` - record recommendation
- `GET /connTest/api/history/recommend/?user_id=<uuid>` - user recommendation history

### Recommender System

The `NCFRecommender` class (`connTest/recommender/ncf_recommender.py`) provides:
- `recommend_similar_movies(movie_id, top_k)` - content-based similar movies
- `recommend_for_movie(movie_id, top_k)` - collaborative filtering (users who liked this also liked)

Initialized as singleton via `registry.initialize_recommender()` at Django startup. Model path defaults to `models/ncf_model.pth` or `NCF_MODEL_PATH` env var.

### Data Flow

1. Movie data stored in SQLite (`django/mysite/db.sqlite3`)
2. Rating statistics computed from `learning/ml-1m/ratings.dat` via pandas (loaded once per process, cached)
3. Recommendations served from loaded PyTorch model (NCF primary, LightGCN available)
4. Recommendation history stored in `RecommendationHistory` model with client-generated UUID

## File Structure

```
├── wechatdevs/              # WeChat Mini-Program
│   ├── app.js               # API config, UUID generation
│   └── pages/               # UI pages
├── django/mysite/           # Django backend
│   ├── connTest/
│   │   ├── models.py        # Movie, Genre, RecommendationHistory
│   │   ├── views.py         # API endpoints
│   │   ├── urls.py          # URL routing
│   │   └── recommender/     # NCF recommender wrapper
│   └── manage.py
├── learning/                # ML training code
│   ├── models/              # NCF, LightGCN model definitions
│   ├── data/                # MovieLens data loaders
│   ├── train_ncf.py         # NCF training script
│   └── train_lightgcn.py    # LightGCN training script
├── models/                  # Saved PyTorch models
│   ├── ncf_model.pth
│   └── lightgcn_model.pth
└── run_server.py            # Server startup with port management
```

## Development Notes

- **Port**: Server runs on port 8080 by default
- **CORS**: Configured to allow all origins for development (`CORS_ALLOW_ALL_ORIGINS = True`)
- **Dataset**: MovieLens 1M (6,040 users, 3,706 movies, 1M ratings) in `learning/ml-1m/`
- **WeChat**: Production requires HTTPS; development uses `getApiBaseUrl()` in `app.js`
