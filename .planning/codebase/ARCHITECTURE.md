# Architecture

**Analysis Date:** 2026-03-21

## Pattern Overview

**Overall:** Three-Tier Client-Server Architecture with Embedded ML Layer

**Key Characteristics:**
- Frontend: WeChat Mini Program (client)
- Backend: Django REST API (server)
- ML Layer: TensorFlow neural network with pre-computed embeddings
- Data: SQLite database + pickle-serialized preprocessed data
- Stateless API design with hardcoded model data

## Layers

### Frontend Layer (WeChat Mini Program)
- **Purpose:** User interface for movie browsing and recommendation requests
- **Location:** `wechatdevs/`
- **Contains:** Mini Program pages, styles, logic, WeUI components
- **Depends on:** Django REST API via HTTP requests
- **Used by:** WeChat app users

### API Layer (Django)
- **Purpose:** RESTful API endpoints serving recommendation requests
- **Location:** `django/mysite/`
- **Contains:** URL routing, view controllers, Django app configuration
- **Depends on:** ML recommendation functions, pickle data files
- **Used by:** WeChat Mini Program frontend

### ML Recommendation Layer
- **Purpose:** Core recommendation algorithms using neural network embeddings
- **Location:** `django/mysite/connTest/my_data.py`
- **Contains:** Recommendation functions (random, same-type, collaborative filtering)
- **Depends on:** Pre-computed feature matrices stored in pickle files
- **Used by:** Django view layer (`connTest/views.py`)

### Data Layer
- **Purpose:** Storage for trained model artifacts and preprocessed data
- **Location:** `learning/`
- **Contains:** Pickle files (preprocess.p, movie_matrics.p, users_matrics.p), TensorFlow model files
- **Depends on:** None (static data files)
- **Used by:** ML Recommendation Layer

## Data Flow

### User Recommendation Flow

1. **WeChat Mini Program** (`pages/movies/movies.js`)
   - User selects a movie and recommendation mode
   - Sends POST request to Django API with movie_id

2. **Django URL Router** (`mysite/urls.py`)
   - Routes `/connTest/post_st_movies/` or `/connTest/post_of_movies/` to views

3. **Django Views** (`connTest/views.py`)
   - Receives HTTP POST request
   - Extracts movie_id from request
   - Calls appropriate function in `my_data.py`

4. **ML Functions** (`connTest/my_data.py`)
   - Loads pickle data files (preprocess.p, movie_matrics.p, users_matrics.p)
   - Performs matrix operations using NumPy
   - Returns list of recommended movies

5. **Response Flow**
   - Views serializes results to JSON
   - Returns HTTP response to Mini Program
   - Mini Program renders movie recommendations

### Initial Load Flow

1. Mini Program loads (`movies.js` onLoad)
2. Calls `get_rand_movies()` via GET request
3. Django returns 5 random movies from dataset
4. Mini Program displays movies for user selection

## Key Abstractions

### Movie Data Structure
- **Purpose:** Standard movie representation across layers
- **Structure:** `{movie_id, movie_name, movie_genres}`
- **Used in:** All API responses from `connTest/views.py`
- **Pattern:** JSON object with string keys "0" through "4"

### Recommendation Mode
- **Purpose:** Two recommendation strategies
- **Values:** 0 (same-type), 1 (collaborative filtering)
- **Implementation:** Radio button selection in Mini Program
- **Pattern:** Conditional dispatch in `recommend_movies()` function

### Pickle Data Files
- **Purpose:** Serialized preprocessed ML data
- **Files:**
  - `preprocess.p` - Original data, mappings, raw datasets
  - `movie_matrics.p` - 200-dimensional movie feature vectors (3883 x 200)
  - `users_matrics.p` - 200-dimensional user feature vectors (6040 x 200)
- **Pattern:** Loaded on-demand via `pickle.load()` in each function call

## Entry Points

### WeChat Mini Program
- **Entry:** `wechatdevs/app.js` (App initialization)
- **Triggers:** WeChat app launch
- **Responsibilities:** Initialize global data, login handling
- **Main Page:** `wechatdevs/pages/movies/movies.js` (default tab)

### Django Server
- **Entry:** `django/mysite/manage.py` (development server)
- **WSGI Entry:** `django/mysite/mysite/wsgi.py`
- **Triggers:** HTTP requests from clients
- **Responsibilities:** Route requests, execute views, return JSON

### API Endpoints
| Endpoint | Method | Function | Description |
|----------|--------|----------|-------------|
| `/connTest/` | GET/POST | `index` | Test endpoint |
| `/connTest/get_rand_movies/` | GET | `get_rand_movies` | Random 5 movies |
| `/connTest/get_this_movie/` | POST | `get_this_movie` | Single movie details |
| `/connTest/post_st_movies/` | POST | `post_st_movies` | Same-type recommendations |
| `/connTest/post_of_movies/` | POST | `post_of_movies` | Collaborative filtering |

## Neural Network Model

**Architecture:** Multi-Layer Perceptron (MLP) with Embedding Layers
- **Training:** Jupyter Notebook `learning/Final.ipynb`
- **Input Features:** User (ID, gender, age, job) + Movie (ID, categories, title)
- **Embedding Dim:** 200 (final feature vectors)
- **Output:** Predicted rating (dot product of user/movie features)

**Pre-computed Embeddings:**
- Movie embeddings: `movie_matrics.p` (3883 movies x 200 features)
- User embeddings: `users_matrics.p` (6040 users x 200 features)
- Used at runtime for similarity calculations

## State Management

**Frontend State:**
- Mini Program local state in `Page.data`
- No global state management (Redux/Vuex)
- User info stored in `app.globalData`

**Backend State:**
- Stateless API design
- No session management
- CSRF middleware disabled

**ML Data State:**
- No runtime model updates
- Static pickle files loaded per request
- TensorFlow model used only for embedding extraction

## Error Handling

**Strategy:** Minimal error handling throughout

**Frontend:**
- No error callbacks in `wx.request` calls
- Success handler only
- Console logging for debugging

**Backend:**
- No try-catch blocks in views
- No input validation on movie_id
- Direct pickle file loading without error handling

## Cross-Cutting Concerns

**Logging:** `console.log` in Mini Program, no structured logging

**Authentication:** WeChat login only (user info), no API authentication

**Configuration:** Hardcoded values throughout
- API URL: `http://127.0.0.1:8000/connTest`
- Magic numbers: 3883 (movies), 6040 (users), 200 (features)

---

*Architecture analysis: 2026-03-21*
