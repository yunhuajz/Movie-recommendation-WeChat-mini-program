# Research Synthesis: Movie Recommendation System

**Project:** YTCL1003 Movie Recommendation System
**Domain:** Academic/Graduation Project - Recommendation System Model Comparison
**Researched:** 2025-03-21
**Synthesized:** 2026-03-21

---

## Executive Summary

This is an academic movie recommendation system graduation project comparing three recommendation algorithms: SVD (classical baseline), NCF (Neural Collaborative Filtering), and LightGCN (graph neural network state-of-the-art). The system serves recommendations through a Django REST API to a WeChat Mini Program frontend, using the MovieLens 1M dataset.

**Recommended approach:** Migrate from the existing TensorFlow 1.x implementation (deprecated) to PyTorch 2.5+ ecosystem. This enables modern model training while maintaining the existing Django backend and WeChat frontend architecture. The project should prioritize algorithm comparison rigor over feature richness—academic evaluators value correct model implementation, fair comparison methodology, and clean evaluation metrics over production-grade features.

**Key risks:** Data leakage in train/test splits (most common error), incorrect LightGCN implementation (subtle graph construction details), unfair baseline comparison (confirmation bias), and deployment performance issues (loading large pickle files per request). Mitigation requires strict adherence to user-stratified splits, careful LightGCN implementation validation per the original paper, documented hyperparameter tuning for all models, and global model caching in Django.

---

## Key Findings

### From STACK.md - Technology Stack

**Core Framework:**
- **PyTorch 2.5+** - Modern deep learning framework replacing deprecated TF 1.x
- **Python 3.10+** - Project already uses this version; full PyTorch compatibility
- **CUDA 12.1+** - Optional GPU acceleration for 5-10x training speedup

**Model Libraries:**
- **scikit-surprise 1.1.4** - SVD baseline with built-in cross-validation
- **torch-geometric 2.6+** - LightGCN graph convolution operations
- **PyTorch native** - NCF custom implementation for full architectural control

**Critical Version Requirements:**
- numpy 1.26+ (avoid 2.0 - breaking changes)
- torch-geometric must match PyTorch version
- All packages compatible with Python 3.10

**What NOT to Use:**
- TensorFlow 1.x (deprecated, obsolete API)
- Pickle for model serialization (use PyTorch .pth format instead)
- SQLite for experiment tracking (use TensorBoard)

### From FEATURES.md - Feature Landscape

**Table Stakes (Must Have):**
- Movie display with title, year, genres
- Basic recommendations (same-type and user-based)
- Random movie selection as entry point
- Rating display (average from dataset)

**Differentiators (Should Have):**
- **Three-model comparison** - Core thesis contribution, side-by-side recommendations
- **Recommendation history** - Track which model recommended what
- **Model attribution** - Show "Recommended by LightGCN"
- **Genre filtering** - Dataset-supported discovery
- **Popularity/rating rankings** - Alternative entry points

**Anti-Features (Explicitly Avoid):**
- Search functionality (MovieLens has English titles only)
- User login/authentication (adds complexity without academic value)
- Real-time recommendations (requires online learning infrastructure)
- Multi-modal features (no posters/descriptions in dataset)
- Rating submission (would affect dataset reproducibility)

**Academic Evaluator Priorities:**
1. Algorithm Understanding (40%) - Correct implementation, proper metrics
2. System Completeness (30%) - End-to-end functionality
3. Data Handling (20%) - Proper preprocessing, splits
4. Presentation (10%) - UI clarity, comparison display

### From ARCHITECTURE.md - Architecture Patterns

**Recommended Structure:**
```
models/           # SVD, NCF, LightGCN implementations
backend/          # Django API (thin layer)
wechatdevs/       # WeChat Mini Program frontend
experiments/      # Results, plots, comparison
deployment/       # Model selector, API wrapper
```

**Key Patterns:**
1. **Model Abstraction Layer (Strategy Pattern)** - Unified interface for SVD/NCF/LightGCN enabling fair comparison
2. **Repository Pattern** - Abstract data access (pickle files, SQLite) for testability
3. **Feature Store Pattern** - Pre-compute embeddings for fast inference

**Critical Build Order:**
1. Data layer (unified loader, 8:1:1 split)
2. Common utilities (evaluator, base interface)
3. SVD model (baseline validation)
4. NCF model (PyTorch implementation)
5. LightGCN model (graph construction)
6. Comparison & selection
7. Django API integration
8. Mini Program updates

**Anti-Patterns to Avoid:**
- Loading model data on every request (120MB+ per request)
- Tight coupling between model and API (scattered TF/PyTorch code in views)
- Mixed training and serving code (Jupyter notebooks in production)
- Hardcoded paths and magic numbers

### From PITFALLS.md - Critical Pitfalls

**Critical Pitfalls (Cause Rewrites):**

1. **Data Leakage in Train/Test Split** - Most common error
   - Avoid standard sklearn train_test_split (assumes IID data)
   - Use user-stratified split or leave-one-last-out
   - Verify: if Precision@10 > 0.3, something is wrong (should be 0.15-0.20)

2. **Inconsistent Evaluation Metrics Across Models**
   - SVD outputs ratings (RMSE applicable), NCF/LightGCN output probabilities/rankings
   - Use same test set, same K, same candidate set for all models
   - Standardize on Precision@K, Recall@K, NDCG@K for comparison

3. **Wrong LightGCN Implementation**
   - Must use bipartite graph: A = [[0, R], [R.T, 0]]
   - No activation functions between layers (key difference from GCN)
   - Layer combination: weighted sum of all layer embeddings
   - Use BPR loss, not MSE

4. **Unfair Baseline Configuration**
   - Fix embedding dimension across ALL models (e.g., 64 or 128)
   - Tune baselines with same effort: grid search SVD factors, NCF layers, LightGCN layers
   - Use validation set for hyperparameter selection (not test set)
   - Run multiple random seeds, report mean ± std

5. **Cold Start Handling Failure**
   - System tested only on users with many ratings
   - Implement fallback to popular movies for new users
   - Test with users who have rated only 1-2 movies

6. **Reproducibility Failure**
   - Set random seeds: Python, NumPy, PyTorch, CUDA
   - Make cudnn deterministic (slower but reproducible)
   - Save exact hyperparameters, dataset version, model checkpoints

7. **Django Deployment Issues**
   - Load model once at startup (global cache), not per request
   - Use model.eval() and torch.no_grad() for inference
   - Limit concurrent model inference (thread pool)

8. **WeChat Mini Program API Security**
   - Use environment variables for SECRET_KEY
   - Proper ALLOWED_HOSTS (not ['*'])
   - HTTPS required for production
   - API rate limiting

---

## Implications for Roadmap

### Suggested Phase Structure

**Phase 1: Data Foundation (Days 1-2)**
- Unified MovieLens 1M data loader
- User-stratified train/val/test split (8:1:1) with NO data leakage
- ID remapping (MovieLens IDs have gaps)
- Graph construction for LightGCN (sparse adjacency matrix)
- Common evaluation utilities (RMSE, Precision@K, Recall@K, NDCG)

*Rationale:* All models depend on correct data pipeline. Data leakage discovered later invalidates all results.

*Features delivered:* Data infrastructure for all features

*Pitfalls to avoid:* Data leakage (Pitfall 1), MovieLens ID errors (M2)

*Research needed:* NO - patterns are well-documented

---

**Phase 2: Baseline Model - SVD (Day 2)**
- scikit-surprise SVD implementation
- Grid search hyperparameters: factors=[50, 100, 200], regularization
- Evaluation on standard metrics
- Embedding export for API use

*Rationale:* Simplest model validates the pipeline. If SVD doesn't work, something is wrong with data split.

*Features delivered:* First working recommendation capability

*Pitfalls to avoid:* Unfair baseline tuning (Pitfall 4)

*Research needed:* NO - Surprise library is straightforward

---

**Phase 3: Neural Model - NCF (Days 2-3)**
- PyTorch implementation following He et al. 2017 paper
- Architecture: Embedding layers -> Concat -> MLP -> Sigmoid
- BPR loss with negative sampling
- Hyperparameter tuning: layers, dropout, learning rate

*Rationale:* Neural baseline before graph approach. Validates PyTorch pipeline.

*Features delivered:* Second model for comparison

*Pitfalls to avoid:* Wrong NCF loss (M1), incorrect negative sampling (M1)

*Research needed:* MEDIUM - Implementation details matter

---

**Phase 4: Innovation Model - LightGCN (Days 3-4)**
- PyTorch Geometric implementation
- Bipartite graph construction (users + items as nodes)
- Symmetric normalization: D^-0.5 @ A @ D^-0.5
- NO activation functions between layers
- Layer combination: weighted average
- BPR loss training

*Rationale:* Core thesis innovation. Most complex implementation requiring careful validation.

*Features delivered:* Third model completing comparison

*Pitfalls to avoid:* Wrong LightGCN implementation (Pitfall 3), data leakage (Pitfall 1)

*Research needed:* HIGH - Implementation subtleties critical

---

**Phase 5: Model Comparison & Evaluation (Day 5)**
- Standardized evaluation pipeline (same test set, same K)
- Comparison tables: RMSE (SVD only), Precision@K, Recall@K, NDCG@K
- Visualization: bar charts, line graphs
- Statistical significance testing
- Model selection based on metrics

*Rationale:* Academic value depends on fair, rigorous comparison.

*Features delivered:* Evaluation infrastructure, comparison capability

*Pitfalls to avoid:* Inconsistent evaluation (Pitfall 2), unfair baseline (Pitfall 4), metric misinterpretation (M4)

*Research needed:* LOW - Standard ML evaluation patterns

---

**Phase 6: Django API Integration (Day 6)**
- Model abstraction layer (Strategy Pattern)
- Global model loading (NOT per request)
- Recommendation endpoints: same-type, user-based
- Error handling, API responses
- Security hardening (env vars, ALLOWED_HOSTS)

*Rationale:* Connect models to frontend. Performance and security critical.

*Features delivered:* Working API for all recommendation features

*Pitfalls to avoid:* Django deployment issues (Pitfall 7), security vulnerabilities (Pitfall 8)

*Research needed:* LOW - Standard Django patterns

---

**Phase 7: Frontend Enhancement (Days 7-8)**
- WeChat Mini Program pages: detail, rank, history
- Model comparison display (side-by-side)
- Genre filtering UI
- Loading indicators, error handling
- HTTPS configuration

*Rationale:* Demonstrate system to evaluators. UX affects presentation score.

*Features delivered:* All table stakes, differentiators complete

*Pitfalls to avoid:* Cold start failure (Pitfall 5), no loading indicators (UX)

*Research needed:* LOW - WeChat Mini Program patterns well-documented

---

## Research Flags

### Phases Requiring Deeper Research

| Phase | Research Level | Why |
|-------|----------------|-----|
| Phase 4 - LightGCN | HIGH | Implementation subtleties (no activation, bipartite graph, layer aggregation) easy to get wrong. Review original paper implementation. |
| Phase 3 - NCF | MEDIUM | Negative sampling strategy, BPR loss implementation details. |

### Phases Using Standard Patterns

| Phase | Research Level | Why |
|-------|----------------|-----|
| Phase 1 - Data | LOW | Standard ML preprocessing patterns well-documented |
| Phase 2 - SVD | LOW | scikit-surprise library handles implementation |
| Phase 5 - Evaluation | LOW | Standard recommendation metrics (Precision@K, NDCG) |
| Phase 6 - Django API | LOW | Standard web API patterns |
| Phase 7 - Frontend | LOW | WeChat Mini Program documentation comprehensive |

---

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| **Stack** | HIGH | PyTorch ecosystem mature, versions verified for compatibility |
| **Features** | HIGH | Dataset constraints are clear, PROJECT.md well-defined |
| **Architecture** | HIGH | Established patterns (Strategy, Repository), existing codebase provides context |
| **Pitfalls** | MEDIUM-HIGH | WebSearch sources + academic papers + project context. Some pitfalls from experience rather than official sources |

### Known Gaps

1. **LightGCN Implementation Details:** While the paper is clear, actual implementation subtleties (exact normalization, layer initialization) may require iterative debugging. Budget extra time for Phase 4.

2. **MovieLens 1M Specifics:** Dataset quirks (ID gaps, genre format) are documented but may surface edge cases during preprocessing.

3. **Django + PyTorch Integration:** Threading model interactions between Django and PyTorch may require testing under concurrent load.

4. **WeChat Mini Program Constraints:** Platform-specific requirements (HTTPS, request format) should be verified against current WeChat documentation.

---

## Aggregated Sources

### Official Documentation (HIGH confidence)
- PyTorch 2.5 Release Notes - https://pytorch.org/blog/
- scikit-surprise Documentation - https://surprise.readthedocs.io/
- PyTorch Geometric Documentation - https://pytorch-geometric.readthedocs.io/
- Django Security Documentation - https://docs.djangoproject.com/
- PyTorch Reproducibility Notes - https://pytorch.org/docs/stable/notes/randomness.html

### Academic Papers (HIGH confidence)
- LightGCN: He et al., SIGIR 2020 - https://arxiv.org/abs/2002.02126
- NCF: He et al., WWW 2017 - https://arxiv.org/abs/1708.05031
- SVD (Netflix Prize foundational work)

### Project Context (HIGH confidence)
- CLAUDE.md - Existing codebase analysis
- PROJECT.md - Requirements specification

### Industry/Community (MEDIUM confidence)
- Towards Data Science: Common Mistakes in Recommender Systems
- Medium: Preventing Data Leakage in Recommender Systems
- Netflix Research Blog (architecture patterns)
- WeChat Mini Program Development Guidelines

---

## Summary for Roadmapper

**This is an academic project where correctness trumps features.** The core value is rigorous comparison of three recommendation algorithms (SVD, NCF, LightGCN) with fair evaluation methodology.

**Critical path:** Data preprocessing (no leakage) -> SVD validation -> NCF -> LightGCN (careful implementation) -> Fair evaluation -> API integration -> Frontend demonstration

**Biggest risks:** Data leakage invalidating results, incorrect LightGCN implementation, unfair baseline comparison, deployment performance issues.

**Success criteria:**
- All three models trained with proper hyperparameter tuning
- Fair comparison using same test set, same metrics
- LightGCN outperforms NCF which outperforms SVD (expected ranking)
- Django API serves recommendations in <2 seconds
- WeChat Mini Program demonstrates all three models

**Recommendation:** Proceed with confidence. The technology stack is mature, patterns are established, and pitfalls are well-documented. Budget extra time for Phase 4 (LightGCN) due to implementation complexity.

---

*Synthesized from: STACK.md, FEATURES.md, ARCHITECTURE.md, PITFALLS.md*
*Ready for requirements definition and roadmap creation*
