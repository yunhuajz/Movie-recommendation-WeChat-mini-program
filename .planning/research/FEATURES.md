# Feature Landscape: Movie Recommendation System

**Domain:** Movie Recommendation System (Academic Project)
**Researched:** 2025-03-21
**Project Context:** Graduation project (毕设) with MovieLens 1M dataset

---

## Executive Summary

For an academic movie recommendation system using MovieLens 1M dataset, the feature landscape must balance **academic rigor** (algorithm comparison) with **user-facing functionality** (demonstrating model capabilities). The dataset constraints (6,040 users, 3,883 movies, ratings only) limit what's feasible, but basic movie discovery and recommendation display features are well-supported.

**Key Insight:** Focus on features that showcase the three models (SVD, NCF, LightGCN) rather than competing with production systems like Netflix.

---

## Table Stakes

Features users expect in any movie recommendation system. Missing these makes the product feel incomplete.

| Feature | Why Expected | Complexity | Data Support | Priority |
|---------|--------------|------------|--------------|----------|
| **Movie Display** | Users need to see what movies exist | Low | movies.dat (title, year, genres) | P0 |
| **Basic Recommendations** | Core purpose of the system | Low | ratings.dat + model output | P0 |
| **Genre Information** | Users want to know movie types | Low | movies.dat Genres field | P0 |
| **Rating Display** | Shows movie quality/popularity | Low | ratings.dat average | P0 |
| **Random Movie Selection** | Entry point for recommendations | Low | Random from movie list | P0 |
| **Movie Detail View** | Basic info about a selected movie | Medium | movies.dat + computed stats | P1 |

**Notes:**
- All table stakes features are supported by MovieLens 1M dataset
- These form the MVP for demonstrating the recommendation algorithm
- No external data (posters, descriptions, cast) available in dataset

---

## Differentiators

Features that set this academic project apart from basic implementations.

| Feature | Value Proposition | Complexity | Academic Value | Priority |
|---------|-------------------|------------|----------------|----------|
| **Three-Model Comparison** | Showcase SVD vs NCF vs LightGCN | High | Core thesis contribution | P0 |
| **Recommendation History** | Track which model recommended what | Medium | Demonstrates model differences | P1 |
| **Model Attribution** | Show "Recommended by LightGCN" | Low | Reinforces academic focus | P1 |
| **Genre Filtering** | Filter movies by type before recommending | Low | Shows dataset utilization | P1 |
| **Popularity/Rating Rankings** | Alternative discovery mechanisms | Low | Dataset-supported feature | P2 |
| **Top-K Recommendation Display** | Configurable number of results | Low | Standard for evaluation | P1 |

**Why These Differentiate:**
- Most academic projects only implement one algorithm
- Model comparison is the core innovation (LightGCN as 2020 SOTA)
- History feature uniquely shows model behavior over time
- Dataset-native features demonstrate data understanding

---

## Anti-Features

Features to explicitly NOT build, with rationale.

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| **Search Functionality** | MovieLens 1M uses English titles only; Chinese users cannot search effectively | Genre filtering as primary discovery |
| **User Login/Authentication** | Adds complexity without academic value; user tracking can use local storage | Simple device-based user_id |
| **Real-time Recommendations** | Requires online learning infrastructure; beyond scope | Pre-computed recommendations |
| **Multi-modal Features** | No poster images, trailers, or descriptions in dataset | Text-only display with genres |
| **Social Features** | No user profile data in MovieLens; friends system requires new data | Focus on algorithm comparison |
| **Rating/Review Submission** | Would require write-back to dataset; affects reproducibility | Read-only recommendations |
| **Personalized User Profiles** | No user demographic data beyond ID | Anonymous recommendations based on selected movie |
| **A/B Testing Framework** | Complex infrastructure; limited time | Manual model comparison display |
| **Favorite/Watchlist** | Non-core feature; distracts from recommendation focus | Recommendation history instead |
| **Content-based Filtering** | MovieLens lacks plot summaries, keywords | Use collaborative filtering only |

**Rationale:**
- Dataset constraints make many features impossible
- Academic project focus: algorithm innovation > feature richness
- Time constraint (1.5-2 weeks): prioritize model comparison
- Avoid scope creep that doesn't contribute to thesis

---

## Feature Dependencies

```
Movie Display (movies.dat)
    ├── Basic Recommendations (requires movie selection)
    │       └── Three-Model Comparison (requires all models trained)
    │               └── Recommendation History (requires model attribution)
    │
    ├── Genre Information (movies.dat)
    │       └── Genre Filtering (genre info + UI)
    │
    ├── Rating Display (compute from ratings.dat)
    │       └── Rating Rankings (sort by computed rating)
    │
    └── Movie Detail View (aggregates above)
            └── Random Movie Selection (entry point)

Popularity Rankings (compute from ratings.dat count)
    └── Popular Movies Display
```

**Critical Path:**
1. Data preprocessing (all features depend on this)
2. Movie display API (foundation)
3. Single model recommendation (baseline)
4. Three-model comparison (core differentiator)
5. History/replay features (enhancement)

---

## MVP Recommendation (Academic Focus)

### Phase 1: Core Algorithm (Must Have)

1. **Three-Model Training** - SVD, NCF, LightGCN
   - Academic value: Algorithm comparison
   - Complexity: High (core thesis work)
   - Duration: 3-4 days

2. **Basic Recommendation API** - Deploy best model
   - Academic value: Demonstrates system works
   - Complexity: Medium
   - Duration: 1 day

3. **Movie Display** - Show movies from dataset
   - Academic value: Entry point for recommendations
   - Complexity: Low
   - Duration: 2 hours

### Phase 2: Differentiation (Should Have)

4. **Model Comparison Display** - Show all three recommendations side-by-side
   - Academic value: Core differentiator
   - Complexity: Medium
   - Duration: 1 day

5. **Recommendation History** - Track which model was used
   - Academic value: Shows model behavior
   - Complexity: Medium
   - Duration: 1 day

6. **Genre Filtering** - Filter by movie type
   - Academic value: Dataset utilization
   - Complexity: Low
   - Duration: 2-3 hours

### Phase 3: Enhancement (Nice to Have)

7. **Rating/Popularity Rankings** - Alternative discovery
   - Academic value: Additional dataset feature
   - Complexity: Low
   - Duration: 2-3 hours

8. **Movie Detail Page** - Enhanced information display
   - Academic value: Better UX
   - Complexity: Medium
   - Duration: Half day

---

## Dataset-Specific Feature Mapping

### MovieLens 1M Supports:

| Feature | Data Source | Implementation Difficulty |
|---------|-------------|--------------------------|
| Movie title | movies.dat | Easy |
| Release year | movies.dat (in title) | Easy |
| Genre tags | movies.dat (18 genres) | Easy |
| Average rating | ratings.dat (compute) | Easy |
| Rating count | ratings.dat (compute) | Easy |
| User-movie interaction | ratings.dat | Easy |
| Timestamp | ratings.dat | Medium |

### MovieLens 1M Does NOT Support:

| Feature | Missing Data | Workaround |
|---------|--------------|------------|
| Movie posters | No image data | Text-only UI |
| Plot summaries | No description field | Display title only |
| Cast/Crew | No personnel data | Omit |
| User demographics | Only user_id | Anonymous mode |
| Movie trailers | No media files | Omit |
| Reviews/Comments | No text data | Omit |
| Multi-language titles | English only | Accept limitation |

---

## Complexity Assessment

### Low Complexity (2-4 hours)
- Movie list display
- Genre filter dropdown
- Basic recommendation result display
- Model attribution label ("Powered by LightGCN")
- Average rating calculation

### Medium Complexity (Half day - 1 day)
- Recommendation history database schema
- Model selection UI (SVD/NCF/LightGCN toggle)
- Movie detail page with aggregated stats
- Ranking lists (popular/top-rated)
- Django API endpoints

### High Complexity (1-3 days)
- LightGCN model implementation
- Three-model comparison interface
- Recommendation history with replay
- WeChat mini-program page navigation
- Model training pipeline

---

## Academic Project-Specific Considerations

### What Evaluators Look For:

1. **Algorithm Understanding** (40%)
   - Correct implementation of three models
   - Proper evaluation metrics (RMSE, Precision@K, Recall@K, NDCG)
   - Clear comparison methodology

2. **System Completeness** (30%)
   - End-to-end functionality
   - API design quality
   - Frontend-backend integration

3. **Data Handling** (20%)
   - Proper dataset preprocessing
   - Train/validation/test split
   - Feature extraction

4. **Presentation** (10%)
   - UI clarity
   - Result visualization
   - Model comparison display

### Features That Impress Evaluators:

- Side-by-side model comparison (rare in student projects)
- Recommendation history showing model differences
- Clean evaluation metrics presentation
- Genre-based filtering (shows data understanding)

---

## Final Feature List (Aligned with PROJECT.md)

### Confirmed Features (from PROJECT.md):

| Feature | Category | Complexity | Rationale |
|---------|----------|------------|-----------|
| Random movie display | Table Stakes | Low | Entry point |
| Same-type recommendation | Table Stakes | Low | Basic functionality |
| User-based recommendation | Table Stakes | Low | Basic functionality |
| Three-model comparison | Differentiator | High | Core thesis |
| Type/genre filtering | Differentiator | Low | Dataset-supported |
| Popular ranking | Differentiator | Low | Dataset-supported |
| Rating ranking | Differentiator | Low | Dataset-supported |
| Movie detail page | Differentiator | Medium | Enhanced UX |
| Recommendation history | Differentiator | Medium | Academic value |

### Explicitly Excluded (Anti-Features):

- Search (dataset limitation)
- User login (scope)
- Real-time learning (complexity)
- Rating submission (dataset integrity)
- Favorites/watchlist (distraction)
- Social features (no data)

---

## Sources

- MovieLens Dataset Documentation: https://grouplens.org/datasets/movielens/
- LightGCN Paper (SIGIR 2020): https://arxiv.org/abs/2002.02126
- Surprise Library Documentation: https://surprise.readthedocs.io/
- Netflix Recommendation Research: https://research.netflix.com/
- Academic Recommendation Systems Survey (2024): Web search results
- WeChat Mini Program Development Guidelines: https://developers.weixin.qq.com/miniprogram/dev/framework/

**Confidence Assessment:**
| Area | Confidence | Notes |
|------|------------|-------|
| Table Stakes | HIGH | Standard recommendation system features |
| Differentiators | HIGH | Based on PROJECT.md requirements |
| Anti-Features | HIGH | Dataset constraints are clear |
| Complexity | MEDIUM | Estimated based on experience |

---

*Research conducted for academic movie recommendation system graduation project using MovieLens 1M dataset.*
