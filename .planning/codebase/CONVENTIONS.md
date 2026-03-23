# Coding Conventions

**Analysis Date:** 2026-03-21

---

## Code Style

### Python

**Style Guide:** No strict PEP 8 adherence observed

**Indentation:** 4 spaces (standard)

**Line Length:** Mixed, some long lines (>100 chars)

**Observed Patterns:**
- Function definitions use `snake_case`
- Variable names use `snake_case`
- Mixed spacing around operators

**Example from `my_data.py`:**
```python
# Good - clear naming
def get_random_movies(PROJECT_ROOT):
    title_count, title_set, genres2int, features, targets_values, ratings, users, movies, data, movies_orig, users_orig = pickle.load(...)

# Issue - long line, tuple unpacking too verbose
title_count, title_set, genres2int, features, targets_values, ratings, users, movies, data, movies_orig, users_orig = pickle.load(open(os.path.join(PROJECT_ROOT,'preprocess.p'), mode='rb'))
```

### JavaScript (Mini Program)

**Style:** Functional with ES6 features

**Naming:**
- Functions: `camelCase`
- Variables: `camelCase`
- Constants: `UPPER_CASE` (e.g., `API_BASE_URL`)

**Example from `movies.js`:**
```javascript
const API_BASE_URL = 'http://127.0.0.1:8000/connTest';

Page({
  data: {
    movies: null,
    recommend_mode: null,
  },

  radioChange: function (e) {
    this.setData({ recommend_mode: e.detail.value });
  },
});
```

---

## Naming Conventions

### Files

| Type | Pattern | Examples |
|------|---------|----------|
| Python modules | `snake_case.py` | `my_data.py`, `settings.py` |
| Django apps | `camelCase` or descriptive | `connTest/` |
| JS files | `kebab-case.js` | `movies.js`, `util.js` |
| Config files | `snake_case.json` | `app.json`, `sitemap.json` |
| Data files | `snake_case.p` | `preprocess.p`, `movie_matrics.p` |
| Notebooks | `PascalCase.ipynb` | `Final.ipynb` |

### Variables

| Language | Pattern | Examples |
|----------|---------|----------|
| Python | `snake_case` | `movie_id`, `PROJECT_ROOT` |
| Python (constants) | `UPPER_CASE` | `PROJECT_ROOT` (parameter) |
| JavaScript | `camelCase` | `movieId`, `recommendMode` |
| JavaScript (constants) | `UPPER_CASE` | `API_BASE_URL` |

### Functions

| Language | Pattern | Examples |
|----------|---------|----------|
| Python | `snake_case` | `get_random_movies()`, `recommend_same_type_movie()` |
| JavaScript | `camelCase` | `getRandMovies()`, `radioChange()` |

---

## Import Patterns

### Python

**Standard library first:**
```python
import os
import pickle
import random

import numpy as np
import pandas as pd
from django.http import HttpResponse
```

**Django pattern:**
```python
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from . import my_data
```

**Issues observed:**
- No `__future__` imports
- No type hints in imports
- Relative imports using `from . import`

### JavaScript

**Mini Program - no explicit imports:**
- Uses global `Page()` constructor
- Uses global `wx` object for WeChat APIs
- No ES6 `import/export` syntax

---

## Error Handling Patterns

### Python

**Current pattern - minimal error handling:**
```python
# In views.py - direct access without validation
def get_this_movie(request):
    movie_id = request.POST['movie_id']  # KeyError if missing
    movie_id = int(movie_id)  # ValueError if not int
```

**Missing:**
- Try/except blocks
- Input validation
- Graceful error responses
- HTTP status codes

### JavaScript

**Current pattern - success only:**
```javascript
wx.request({
  url: API_BASE_URL + '/post_st_movies/',
  success(res) {
    that.setData({ movies: res.data });
  }
  // No fail handler
});
```

**Missing:**
- Error callbacks
- Retry logic
- User feedback on failures

---

## Documentation Patterns

### Python

**Docstrings:** None observed

**Comments:** Minimal, mostly in Chinese

**Example:**
```python
#电影ID转下标的字典，数据集中电影ID跟下标不一致，比如第5行的数据电影ID不一定是5
movieid2idx = {val[0]:i for i, val in enumerate(movies.values)}
```

### JavaScript

**JSDoc:** Not used

**Comments:** Auto-generated lifecycle comments

```javascript
/**
 * 页面的初始数据
 */
data: {
  movies: null,
}

/**
 * 生命周期函数--监听页面加载
 */
onLoad: function (options) {
  this.get_rand_movies();
},
```

---

## Configuration Patterns

### Hardcoded Values

**Magic numbers in `my_data.py`:**
```python
# Should be constants
random.randint(0,3833)  # Movie count
reshape(3883,1)         # Matrix dimension
reshape([1, 200])       # Embedding dimension
reshape(6040,1)         # User count
```

**Hardcoded URLs:**
```javascript
// movies.js
const API_BASE_URL = 'http://127.0.0.1:8000/connTest';
```

**Django settings:**
```python
# Hardcoded instead of env vars
SECRET_KEY = 's1%)i1d743#53us(eeth5opsj#@rvzdu^uksql-_ixe)2_ilw^'
ALLOWED_HOSTS = ['*']
```

---

## Function Patterns

### Python

**Function length:** Generally short (<50 lines)

**Parameters:**
- `PROJECT_ROOT` passed to every function
- No type annotations
- No default values

**Return patterns:**
- Returns lists or numpy arrays
- No structured return types

**Example:**
```python
def get_a_movie(PROJECT_ROOT, movie_id):
    # Load data
    title_count, title_set, ... = pickle.load(...)
    # Mapping
    movieid2idx = {val[0]:i for i, val in enumerate(movies.values)}
    # Return
    this_movie_data = movies_orig[movieid2idx[movie_id]]
    return this_movie_data
```

### JavaScript

**Event handlers:**
```javascript
radioChange: function (e) {
  this.setData({ recommend_mode: e.detail.value });
  console.log(this.data.recommend_mode);
},
```

**API calls:**
```javascript
post_st_movies: function (event) {
  var that = this;  // Classic closure pattern
  wx.request({
    url: API_BASE_URL + '/post_st_movies/',
    data: { movie_id: event.currentTarget.dataset.movie_id },
    method: 'post',
    header: { 'content-type': 'application/x-www-form-urlencoded' },
    success(res) {
      that.setData({ movies: res.data });
    }
  });
},
```

---

## Code Organization

### Python Module Structure

**Django app structure:**
```
connTest/
├── __init__.py
├── admin.py          # Empty/default
├── apps.py           # App config
├── models.py         # Empty (no ORM usage)
├── urls.py           # URL routing
├── views.py          # API endpoints
├── my_data.py        # Business logic
└── migrations/       # Empty
```

**Issues:**
- Business logic (`my_data.py`) mixed with views
- No service layer
- No models (data from pickle files)
- No serializers

### JavaScript Module Structure

**Mini Program page structure:**
```
pages/movies/
├── movies.js         # Logic
├── movies.json       # Config
├── movies.wxml       # Template
└── movies.wxss       # Styles
```

**Standard structure followed:**
- `Page({...})` constructor
- Lifecycle methods
- Event handlers
- API methods

---

## Anti-Patterns Observed

### 1. DRY Violations
```python
# Same pickle loading in every function
title_count, title_set, ... = pickle.load(open(os.path.join(PROJECT_ROOT,'preprocess.p'), mode='rb'))
```

### 2. Magic Numbers
```python
random.randint(0,3833)  # What is 3833?
reshape(6040,1)         # What is 6040?
```

### 3. Tight Coupling
```python
# Views directly depend on my_data functions
st_movies_list = my_data.recommend_same_type_movie(settings.PROJECT_ROOT, movie_id)
```

### 4. Hardcoded Configuration
```python
SECRET_KEY = 'hardcoded-secret'
ALLOWED_HOSTS = ['*']
```

### 5. Silent Failures
```javascript
wx.request({
  success(res) { /* handle success */ }
  // No fail callback
});
```

---

## Recommendations

### Immediate
1. Move magic numbers to constants
2. Add error handling to all functions
3. Extract common pickle loading to utility

### Short-term
1. Add type annotations
2. Use environment variables for config
3. Add docstrings to functions
4. Implement proper logging

### Long-term
1. Refactor to service layer pattern
2. Create Django models for type safety
3. Add input validation layer
4. Implement proper error responses

---

*Conventions analysis: 2026-03-21*
