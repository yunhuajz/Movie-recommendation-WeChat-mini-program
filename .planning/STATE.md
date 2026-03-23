---
gsd_state_version: 1.0
milestone: v1.0
milestone_name: milestone
current_phase: 07
current_plan: Not started
status: completed
last_updated: "2026-03-23T03:37:14.682Z"
progress:
  total_phases: 7
  completed_phases: 7
  total_plans: 21
  completed_plans: 21
---

---
gsd_state_version: 1.0
milestone: v1.0
milestone_name: milestone
current_phase: 07
current_plan: 8
status: completed
last_updated: "2026-03-23T12:00:00.000Z"
progress:
  total_phases: 7
  completed_phases: 6
  total_plans: 21
  completed_plans: 19
---

# State: 电影推荐系统毕设改进

**Current Phase:** 07
**Current Plan:** Not started
**Last Action:** 2026-03-23 - Fixed undefined access and standardized API response handling in movies page

---

## Project Reference

See: .planning/PROJECT.md (updated 2025-03-21)

**Core value:** 通过科学对比实验验证 LightGCN 图神经网络在电影推荐任务上的优越性，为毕业论文提供算法创新点和实验数据支撑。
**Current focus:** Phase 07 — wechat-frontend

---

## Phase Status

| Phase | Name | Status | Requirements | Progress |
|-------|------|--------|--------------|----------|
| 1 | Data Pipeline | Complete | 4/4 | 100% |
| 2 | SVD Baseline | Complete | 4/4 | 100% |
| 3 | NCF Model | Complete | 5/5 | 100% |
| 4 | LightGCN Model | Complete | 6/6 | 100% |
| 5 | Model Comparison | Complete | 4/4 | 100% |
| 6 | Django Backend | In Progress | 9/9 | 100% |
| 7 | WeChat Frontend | In Progress | 4/6 | 67% |

**Overall Progress:** 5/7 phases complete (71%)

---

## Phase 5: Model Comparison (COMPLETE)

Status: All plans complete - Comparison analysis finished

**Requirements:**

- [x] COMP-01: Comprehensive comparison table created
- [x] COMP-02: Comparison charts generated (300 DPI)
- [x] COMP-03: Weighted scoring methodology implemented
- [x] COMP-04: Best model selected and documented

**Key Deliverables:**

- [x] `learning/compare_models.py` - Reproducible comparison script (674 lines)
- [x] `results/comparison_table.md` - Markdown comparison table
- [x] `results/comparison_charts.png` - High-resolution charts (324KB)
- [x] `results/best_model.txt` - Selected: NCF
- [x] `results/analysis_report.md` - Comprehensive analysis (200+ lines)

**Final Model Ranking:**

| Rank | Model | Weighted Score | Best Metrics |
|------|-------|----------------|--------------|
| 1 | **NCF** | 1.0000 | All 6 metrics + training time |
| 2 | SVD | 0.3380 | Baseline performance |
| 3 | LightGCN | 0.1042 | Graph-based approach |

**Key Findings:**

1. **NCF dominates all metrics** with 12.8% better RMSE, 16.6% better MAE, 14.1% better Precision@10
2. **LightGCN underperforms** due to MSE loss function mismatch (hit rate only 46% vs 79% for NCF)
3. **NCF trains 24x faster** than LightGCN (165s vs 3936s)
4. **SVD remains strong baseline** with good balance of simplicity and performance

**Thesis Impact:**

- NCF selected for deployment contradicts initial hypothesis that LightGCN would be best
- This demonstrates scientific rigor - follow data, not assumptions
- LightGCN implementation still valuable as technical contribution

---

## Completed Work

### Phase 1: Data Pipeline (2026-03-22)

- ✓ MovieLensDataLoader: Parses 1M ratings with correct format
- ✓ User-level splitting: 8:1:1 ratio with GroupShuffleSplit, no data leakage
- ✓ Bipartite graph: 9746 nodes (6040 users + 3706 items), undirected edges
- ✓ Evaluator: RMSE, Precision@10, Recall@10, NDCG@10
- ✓ 48/48 tests passing
- ✓ Integration example runs successfully

### Phase 2: SVD Baseline (2026-03-22)

- ✓ SVDModel: Pure NumPy SGD implementation with bias terms
- ✓ 50 latent factors, 20 epochs, training RMSE 0.85
- ✓ Test metrics: RMSE 1.11, MAE 0.93
- ✓ Ranking metrics: P@10 0.21, R@10 0.018, NDCG@10 0.21, HR@10 0.77
- ✓ Model exported: 3.6MB pickle file
- ✓ 11/11 tests passing
- ✓ Training time: 272s (~4.5 minutes)

### Phase 3: NCF Model (2026-03-22 - Complete)

- ✓ NCFModel: PyTorch NeuMF implementation with GMF and MLP branches
- ✓ GMF: 64-dim embeddings, element-wise product
- ✓ MLP: [64, 32, 16] with ReLU activations
- ✓ Model exported from learning.models package
- ✓ Training script: train_ncf.py with early stopping
- ✓ Best model restoration after early stopping
- ✓ Model trained on MovieLens 1M: models/ncf_model.pth
- ✓ Evaluation results: results/ncf_results.json
- ✓ All metrics computed (RMSE: 0.971, MAE: 0.776, P@10: 0.237, R@10: 0.022, NDCG@10: 0.241, HR@10: 0.790)
- ✓ Training time: 164s (~2.7 minutes)
- ✓ Model can be loaded and produces predictions
- ✅ **NCF outperforms SVD baseline** (unexpected best result)

### Phase 4: LightGCN Model (2026-03-22 - Complete)

- ✓ LightGCN: PyTorch implementation with 3 graph convolution layers
- ✓ Symmetric normalization and layer aggregation (1/3 each)
- ✓ Training script: train_lightgcn.py with early stopping
- ✓ Multiple experiments: v1 (sigmoid), v2 (100ep), v3 (200ep)
- ✓ Model trained: models/lightgcn_model.pth
- ✓ Evaluation results: results/lightgcn_results.json
- ✓ Test metrics (best): RMSE: 1.252, MAE: 1.013, P@10: 0.200, R@10: 0.020, NDCG@10: 0.211, HR@10: 0.460
- ⚠️ LightGCN underperforms both NCF and SVD (MSE loss may not be suitable)
- 📊 **Final Ranking: NCF > SVD > LightGCN**

### Phase 5: Model Comparison (2026-03-22 - COMPLETE)

- ✓ comparison_table.md: All 3 models, 6 metrics, improvement percentages
- ✓ comparison_charts.png: 300 DPI, 4 subplots (RMSE/MAE, Ranking, Training Time, Overall Score)
- ✓ best_model.txt: NCF selected with weighted score 1.0000
- ✓ analysis_report.md: 200+ lines, 6 sections, thesis-quality
- ✓ compare_models.py: 7 functions, fully reproducible
- ✓ Weighted scoring: RMSE/MAE 20%, ranking metrics 15% each
- ✅ **NCF selected for deployment** (best on all metrics)

---

## Phase 6: Django Backend (IN PROGRESS)

Status: Plan 04 complete - New API endpoints for movie filtering, rankings, and NCF-based recommendations

**Requirements:**

- [x] API-01: Model abstraction layer (Strategy Pattern) - COMPLETE
- [x] API-02: Type filter API (/api/movies/genre/<genre>/) - COMPLETE
- [x] API-03: Popular movies API (/api/movies/top/popular/) - COMPLETE
- [x] API-04: Rating-based API (/api/movies/top/rating/) - COMPLETE
- [x] API-05: Movie detail API (/api/movies/detail/<movie_id>/) - COMPLETE
- [x] API-08: Global model cache - COMPLETE
- [x] API-09: Deploy NCF model for recommendations - COMPLETE

**Key Deliverables (Plan 01):**

- [x] `django/mysite/connTest/recommender/base.py` - Abstract Recommender interface
- [x] `django/mysite/connTest/recommender/ncf_recommender.py` - NCF implementation
- [x] `django/mysite/connTest/recommender/registry.py` - Global singleton registry
- [x] `django/mysite/connTest/utils.py` - API response utilities
- [x] `django/mysite/connTest/apps.py` - Eager initialization via ready()

**Key Deliverables (Plan 02):**

- [x] `django/mysite/connTest/models.py` - Movie, Genre, RecommendationHistory models
- [x] `django/mysite/connTest/migrations/0001_initial.py` - Initial database migration
- [x] Database schema with indexes for performance

**Key Deliverables (Plan 03):**

- [x] `django/mysite/connTest/migrations/0002_import_movielens_data.py` - Data migration for MovieLens import
- [x] 3,883 movies imported from learning/ml-1m/movies.dat
- [x] 18 genres created with many-to-many relationships
- [x] Reversible migration with reverse_import function

**Key Deliverables (Plan 04):**

- [x] `django/mysite/connTest/views.py` - New API views: movies_by_genre, popular_movies, top_rated_movies, movie_detail
- [x] Updated `post_st_movies` and `post_of_movies` to use NCF recommender
- [x] `django/mysite/connTest/urls.py` - URL patterns for new movie API endpoints
- [x] Lazy loading fix in `recommender/__init__.py` for import issues during migrations

---

### Decision: Data Migration Path Resolution (2026-03-22)

**Context:** Migration needed to locate movies.dat file but initial path calculation was incorrect.

**Decision:** Fixed path resolution to use 4 parent directories from migrations folder.

**Rationale:**

- Migration file at django/mysite/connTest/migrations/
- movies.dat at learning/ml-1m/movies.dat
- 4 parent dirs up reaches project root

**Impact:** Migration now correctly imports all 3,883 movies and 18 genres.

---

## Decisions Made

### Decision: Pure NumPy SVD Implementation (2026-03-22)

**Context:** scikit-surprise requires C++ compiler on Windows which is not available.

**Decision:** Implement SVD from scratch using pure NumPy with SGD.

**Rationale:**

- No external dependencies beyond NumPy/Pandas
- Better understanding of algorithm for thesis
- Easier deployment

**Impact:** None on functionality - achieved same results.

- [Phase 06 Plan 02]: Django models (Genre, Movie, RecommendationHistory) with proper indexes for history queries

---

## Phase 7: WeChat Frontend (IN PROGRESS)

Status: Plan 07 complete - Fail callbacks added to post_st_movies and post_of_movies functions

**Requirements:**

- [x] UI-01: TabBar configuration with Movies, Rankings, History tabs - COMPLETE
- [x] UI-02: Movies page with genre filter dropdown - COMPLETE
- [x] UI-03: Model badge display after recommendations load - COMPLETE
- [x] UI-04: Movie detail page with full information - COMPLETE
- [x] UI-05: History page with model badges - COMPLETE
- [x] UI-06: Error state handling (fail callbacks) - COMPLETE
- [x] UI-07: Centralized API configuration - COMPLETE
- [x] UI-08: Recommendation error handling - COMPLETE
- [x] UI-09: Null guards and API standardization - COMPLETE

**Key Deliverables (Plan 01):**

- [x] `wechatdevs/app.json` - TabBar configuration with History tab
- [x] `wechatdevs/pages/movies/movies.js` - Basic movies loading
- [x] `wechatdevs/pages/movies/movies.wxml` - Movie list UI
- [x] `wechatdevs/pages/movies/movies.wxss` - Basic styles

**Key Deliverables (Plan 02):**

- [x] Genre filter dropdown in movies.js data
- [x] `loadMoviesByGenre()` function with API integration
- [x] `onGenreChange()` picker event handler
- [x] `recordRecommendation()` for history tracking
- [x] Model badge display with conditional visibility

**Key Deliverables (Plan 04):**

- [x] `wechatdevs/pages/detail/detail.json` - Page configuration
- [x] `wechatdevs/pages/detail/detail.js` - Detail page logic with API
- [x] `wechatdevs/pages/detail/detail.wxml` - Detail template
- [x] `wechatdevs/pages/detail/detail.wxss` - Detail styles

**Key Deliverables (Plan 05):**

- [x] `wechatdevs/pages/history/history.json` - Page configuration with WeUI components
- [x] `wechatdevs/pages/history/history.js` - History loading with model colors
- [x] `wechatdevs/pages/history/history.wxml` - History list with model badges
- [x] `wechatdevs/pages/history/history.wxss` - History page styles
- [x] Pagination support (load more)
- [x] Relative timestamp formatting (X minutes/hours/days ago)

**Key Deliverables (Plan 06):**

- [x] `wechatdevs/app.js` - Centralized apiBaseUrl in globalData
- [x] `wechatdevs/pages/movies/movies.js` - Updated to use global API config (5 calls)
- [x] `wechatdevs/pages/rank/rank.js` - Updated to use global API config (2 calls)
- [x] `wechatdevs/pages/detail/detail.js` - Updated to use global API config (1 call)
- [x] `wechatdevs/pages/history/history.js` - Updated to use global API config (1 call)
- [x] All pages use `const app = getApp()` pattern
- [x] No hardcoded API URLs in page files

**Key Deliverables (Plan 07):**

- [x] `wechatdevs/pages/movies/movies.js` - Fail callbacks for post_st_movies and post_of_movies
- [x] Error handling with console.error logging
- [x] User feedback via wx.showToast for network failures

---

### Decision: Django Migration Environment Variable (2026-03-22)

**Context:** Django migrations failed because AppConfig.ready() tried to initialize recommender before learning module was available.

**Decision:** Add DJANGO_SKIP_RECOMMENDER_INIT environment variable to skip recommender initialization during migrations.

**Rationale:**

- Migrations need to run before any model imports work
- Recommender initialization depends on learning module which may not be in PYTHONPATH
- Environment variable provides clean separation between migration and runtime contexts

**Impact:** Migrations now run as: `DJANGO_SKIP_RECOMMENDER_INIT=1 python manage.py migrate`

---

### Decision: NCF Recommender Lazy Loading (2026-03-22)

**Context:** Import of NCFRecommender at module level caused ModuleNotFoundError for 'learning' package during Django migrations.

**Decision:** Implement lazy import using __getattr__ in recommender/__init__.py.

**Rationale:**

- Migrations need to import views.py for URL resolution
- views.py imports get_recommender from recommender.registry
- recommender.__init__.py imports NCFRecommender at module level
- NCFRecommender imports from learning module which requires PROJECT_ROOT in sys.path
- Lazy loading breaks this chain - NCFRecommender only loaded when actually needed

**Impact:** Migrations can now run without DJANGO_SKIP_RECOMMENDER_INIT workaround for module imports (still needed for AppConfig.ready()).

---

### Decision: Genre List Hardcoding (2026-03-23)

**Context:** WeChat Mini Program needed genre filter but backend has no `/api/genres/` endpoint.

**Decision:** Use hardcoded list of 18 MovieLens genres plus 'All' option in client-side code.

**Rationale:**

- MovieLens genres are stable (Action, Adventure, Animation, etc.)
- Simpler than adding new backend endpoint
- Genres list fits well in client data object
- Easy to modify if genres change

**Impact:** Client maintains genre list; changes require code update.

---

### Decision: Model Name Display (2026-03-23)

**Context:** Need to show which recommendation model is being used.

**Decision:** Hardcode modelName as 'NCF' in data object and show badge after recommendations load.

**Rationale:**

- Backend currently only uses NCF model
- Badge appears conditionally (showModelBadge: true after recommendations)
- Simple implementation, no backend changes needed

**Impact:** Badge shows "Based on NCF model recommendation" after user gets recommendations.

---

### Decision: History Page Model Badge Colors (2026-03-23)

**Context:** History page needs to display different model names with distinct colors.

**Decision:** Define modelColors object in history.js with hex color codes for each model.

**Rationale:**

- NCF (Neural Collaborative Filtering) uses blue (#1890ff) - primary color
- SVD (Singular Value Decomposition) uses red (#fa5151) - traditional approach
- LightGCN uses cyan (#10aeff) - graph neural network
- Default gray (#999999) for unknown models
- Color consistency with existing UI patterns

**Impact:** Model badges appear with distinct colors, making it easy to identify which algorithm generated each recommendation.

---

## Notes

- Timeline: 1.5-2 weeks
- Critical path: Phase 1 → Phase 5 → Phase 6 → Phase 7 (Phase 5 complete)
- **Key Finding:** NCF (Neural) > SVD (Traditional) > LightGCN (Graph) in this experiment
- **Thesis Angle:** Despite LightGCN not outperforming, implementation demonstrates graph neural network approach for recommendation
- **Deployment:** NCF selected as best model for Django backend integration
- **Next Phase:** Complete remaining Phase 7 UI work (empty states, final polish)

---

*Last updated: 2026-03-23 after Phase 7 Plan 07 completion - WeChat Mini Program fail callbacks added to recommendation functions*
