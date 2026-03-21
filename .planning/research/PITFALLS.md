# Domain Pitfalls: Movie Recommendation System

**Project:** YTCL1003 Movie Recommendation System (Graduation Project)
**Domain:** Recommender Systems / Deep Learning Model Comparison
**Researched:** 2025-03-21
**Confidence:** MEDIUM (WebSearch-based research, limited official source verification)

---

## Critical Pitfalls

Mistakes that cause rewrites, invalid results, or major project delays.

---

### Pitfall 1: Data Leakage in Train/Test Split

**What goes wrong:**
The most common error in recommendation system evaluation. Users' ratings are not independent—if one user's ratings appear in both train and test sets, information leaks. Worse, temporal splits are ignored (using future ratings to predict past behavior).

**Why it happens:**
- Using standard sklearn `train_test_split` which assumes IID data
- Not considering temporal ordering in ratings (MovieLens has timestamps)
- Splitting by rating records rather than users/items
- Random negative sampling from the entire item set including training items

**Consequences:**
- Inflated metrics that look good but are meaningless
- Models that fail completely in production
- Invalid experimental results for thesis
- Impossible to reproduce claimed performance

**How to avoid:**
```python
# WRONG: Standard random split (data leakage)
from sklearn.model_selection import train_test_split
train, test = train_test_split(ratings, test_size=0.2)  # ❌ LEAKAGE

# CORRECT: User-stratified split with temporal consideration
# Option 1: Leave-one-last-out (per user, last rating to test)
# Option 2: Temporal split by timestamp
# Option 3: User stratified split (all ratings of some users to test)
test_users = np.random.choice(unique_users, size=int(0.1 * n_users), replace=False)
train = ratings[~ratings.user_id.isin(test_users)]
test = ratings[ratings.user_id.isin(test_users)]
```

**Warning signs:**
- Check if same user_id appears in both train and test for user-stratified evaluation
- Verify timestamp ordering (test set should be chronologically after train)
- Compare metrics: if SVD gets Precision@10 > 0.3 on MovieLens 1M, something is wrong (should be 0.15-0.20)

**Phase to address:** Phase 1 (Data Preprocessing)

---

### Pitfall 2: Inconsistent Evaluation Metrics Across Models

**What goes wrong:**
SVD, NCF, and LightGCN output different prediction types—SVD predicts explicit ratings (1-5), NCF/LightGCN predict probabilities (0-1) or rankings. Comparing them requires careful metric alignment that is often done incorrectly.

**Why it happens:**
- SVD outputs predicted ratings → can compute RMSE
- NCF outputs interaction probability → needs threshold or ranking evaluation
- LightGCN outputs embeddings → needs dot product for ranking
- Different negative sampling strategies between training and evaluation
- Inconsistent K values (Precision@5 vs Precision@10)

**Consequences:**
- Unfair comparison favoring one model
- Thesis reviewers spot the inconsistency
- Results cannot be published or defended

**How to avoid:**
```python
# Standardize evaluation pipeline:
# 1. Use the same test set for all models
# 2. For each user in test set:
#    - Get candidate items (unrated items in train)
#    - Score all candidates with model
#    - Rank and get top-K
# 3. Compute metrics consistently

# Metric consistency rules:
# - RMSE: Only for explicit rating predictions (SVD)
# - Precision@K, Recall@K, NDCG@K: For all models
# - Use the same K (10 or 20) across all comparisons
# - Report both overall and per-user averages
```

**Warning signs:**
- Check if NCF/SVD/LightGCN use the same candidate set for evaluation
- Verify that metrics are computed at the same K value
- Ensure negative sampling is consistent (or not used in evaluation)

**Phase to address:** Phase 1 (Data Preprocessing) + Phase 5 (Model Evaluation)

---

### Pitfall 3: Wrong LightGCN Implementation

**What goes wrong:**
LightGCN looks simple (just graph convolution) but has subtle implementation details that are easy to get wrong. Many implementations found online are incorrect or simplified versions.

**Why it happens:**
- Confusing user-item bipartite graph with single-type graph
- Incorrect adjacency matrix normalization (symmetric vs asymmetric)
- Missing self-loops in graph construction
- Wrong aggregation (layer combination vs final layer only)
- Not understanding that LightGCN removes activation functions (unlike GCN)

**Consequences:**
- LightGCN performs worse than expected (even worse than NCF)
- Cannot claim "innovation" if implementation is wrong
- Thesis invalidates its own contribution

**How to avoid:**
```python
# Key implementation checkpoints:
# 1. Adjacency matrix construction:
#    A = [[0, R], [R.T, 0]]  # Bipartite graph
#    D = degree matrix
#    A_norm = D^-0.5 @ A @ D^-0.5  # Symmetric normalization

# 2. No activation functions between layers (this is key!)
#    Traditional GCN: H^(l+1) = relu(A_norm @ H^(l) @ W)
#    LightGCN: E^(l+1) = A_norm @ E^(l)  # NO ACTIVATION

# 3. Layer combination (weighted average of all layers)
#    E_final = sum(alpha_l * E^(l)) for l in 0..K
#    Usually alpha_l = 1/(K+1) (uniform) or learnable

# 4. BPR loss for implicit feedback (not MSE)
#    loss = -log(sigmoid(pos_score - neg_score))
```

**Warning signs:**
- If LightGCN has worse Recall@10 than NCF on MovieLens 1M, implementation is likely wrong
- Check for presence of ReLU/tanh activations between graph layers (should be NONE)
- Verify bipartite graph structure (users and items are separate node types)

**Phase to address:** Phase 3-4 (LightGCN Implementation)

---

### Pitfall 4: Unfair Baseline Configuration

**What goes wrong:**
In model comparison research, there is a temptation to make the "innovative" model (LightGCN) look better by:
- Giving it more hyperparameter tuning
- Using optimized settings for LightGCN but default for baselines
- Running more epochs for LightGCN
- Using different embedding dimensions

**Why it happens:**
- Confirmation bias (wanting LightGCN to be best)
- LightGCN genuinely needs more tuning (more hyperparameters)
- Not documenting baseline tuning process

**Consequences:**
- Thesis reviewers question validity
- Results not reproducible
- Ethical/academic integrity issues

**How to avoid:**
```markdown
# Fair comparison protocol:
1. Fix embedding dimension across ALL models (e.g., 64 or 128)
2. Use same negative sampling strategy (if applicable)
3. Tune baselines with same effort as new model:
   - Grid search SVD: factors=[50, 100, 200], regularization=[0.01, 0.02, 0.05]
   - Grid search NCF: layers=[2,3], dropout=[0.2, 0.5], lr=[0.001, 0.0001]
   - Grid search LightGCN: layers=[2,3,4], node_dropout=[0.0, 0.1]
4. Use validation set for hyperparameter selection (not test set!)
5. Report final results on test set with best validation hyperparameters
6. Run multiple random seeds and report mean ± std

# Documentation requirement:
# - Hyperparameter search space for each model
# - Number of tuning trials
# - Early stopping criteria
# - Random seeds used
```

**Warning signs:**
- If SVD results are significantly worse than published baselines, it was not tuned
- If LightGCN uses 256-dim embeddings while SVD uses 50, comparison is unfair
- If training epochs differ wildly (SVD: 20 epochs, LightGCN: 1000 epochs)

**Phase to address:** Phase 2-4 (Model Training) + Phase 5 (Evaluation)

---

### Pitfall 5: Cold Start Handling Failure

**What goes wrong:**
The system is tested only on users/items with many ratings, but in production, new users/items have zero or few interactions. The system fails completely for these cold-start cases.

**Why it happens:**
- Filtering out users with <20 ratings during preprocessing (convenient but unrealistic)
- Not implementing content-based fallback
- Not testing on cold-start scenarios

**Consequences:**
- System works in demo but fails for real users
- Poor user experience for new users
- Cannot handle new movie additions

**How to avoid:**
```python
# Cold-start handling strategies:
# 1. During evaluation:
#    - Report metrics for cold-start users separately
#    - Cold-start user = <5 ratings in training

# 2. In production deployment:
#    - Popular movies fallback for new users
#    - Content-based similarity for new movies (use genre info)
#    - Hybrid recommendation combining popularity + similarity

# Implementation:
def recommend(movie_id, is_new_user=False):
    if is_new_user or movie_id not in train_set:
        return get_popular_movies(genre=detected_genre)  # Fallback
    return model.recommend(movie_id)  # Model-based
```

**Warning signs:**
- Test with a user who has rated only 1-2 movies
- Test recommendation for a movie not in training set
- Check if there is any fallback mechanism

**Phase to address:** Phase 6 (Deployment)

---

### Pitfall 6: Reproducibility Failure

**What goes wrong:**
Random seeds affect neural network initialization, dropout, negative sampling, and data shuffling. Results vary significantly between runs, making thesis claims unreliable.

**Why it happens:**
- Not setting random seeds (PyTorch, NumPy, Python)
- Using GPU non-deterministic operations (cuda benchmarking)
- Different library versions between runs
- Not saving model checkpoints for reproduction

**Consequences:**
- Cannot reproduce thesis results months later
- Reviewers question result validity
- Defense preparation becomes stressful

**How to avoid:**
```python
# Reproducibility checklist:
import random
import numpy as np
import torch

def set_seed(seed=42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    # Make cudnn deterministic (slower but reproducible)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False

# Save everything:
# - Random seeds used
# - Exact dataset version (MovieLens 1M date downloaded)
# - All hyperparameters (JSON config file)
# - Model architecture summary
# - Training logs with timestamps
# - Final model checkpoint
# - Requirements.txt with specific versions
```

**Warning signs:**
- Run the same experiment 3 times with same seed—results should match exactly
- Run with different seeds—results should be similar (low variance)
- If results vary >5% between runs, reproducibility is compromised

**Phase to address:** Phase 2-4 (Training) + Phase 5 (Evaluation)

---

### Pitfall 7: Django Deployment Issues

**What goes wrong:**
The trained model works in Jupyter notebook but fails when integrated into Django API. Common issues include: model loading overhead, threading issues with PyTorch, memory leaks, and pickle compatibility.

**Why it happens:**
- Loading 500MB+ model file on every request (as noted in CLAUDE.md)
- PyTorch models not thread-safe for concurrent API requests
- Pickle version mismatches between training and deployment environments
- Django running in multi-process mode causing memory bloat

**Consequences:**
- API response time >10 seconds (unusable)
- Server crashes under load
- Model predictions fail intermittently

**How to avoid:**
```python
# Django deployment best practices:

# 1. Load model once at startup (not per request)
# In my_data.py or models.py:
_model = None

def get_model():
    global _model
    if _model is None:
        _model = torch.load('models/best_model.pth', map_location='cpu')
        _model.eval()  # Set to inference mode
    return _model

# 2. Use model.eval() and torch.no_grad() for inference
@torch.no_grad()
def predict(user_id, movie_id):
    model = get_model()
    # ... inference code ...

# 3. Limit concurrent model inference (thread pool)
# Use django-q or celery for heavy inference tasks

# 4. Pre-compute recommendations for popular items
# Cache top-K recommendations in Redis/memory

# 5. Use .pth format with state_dict (smaller, more compatible)
torch.save(model.state_dict(), 'models/model.pth')
# Load: model.load_state_dict(torch.load('models/model.pth'))
```

**Warning signs:**
- Load testing: 10 concurrent requests should complete in <2 seconds each
- Memory monitoring: check if memory grows with each request (leak)
- Test model loading time separately from API logic

**Phase to address:** Phase 6 (Deployment)

---

### Pitfall 8: WeChat Mini Program API Security

**What goes wrong:**
The CLAUDE.md notes "CSRF has been commented out"—this is a security vulnerability. Additionally, hardcoded SECRET_KEY, open ALLOWED_HOSTS, and HTTP (not HTTPS) are issues.

**Why it happens:**
- Development convenience overriding security
- Not understanding production requirements
- Time pressure to make things "just work"

**Consequences:**
- Security vulnerabilities in production
- WeChat may reject mini program submission
- Data breaches or API abuse

**How to avoid:**
```python
# Security checklist for Django deployment:
# 1. Environment variables for secrets
import os
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')

# 2. Proper ALLOWED_HOSTS
ALLOWED_HOSTS = ['your-domain.com', 'your-ip']

# 3. CSRF protection for web (not needed for API-only with auth tokens)
# For mini program: use token-based auth, not session-based

# 4. HTTPS required for production
# Use Let's Encrypt or similar

# 5. API rate limiting
from django.core.cache import cache

def rate_limited(request):
    client_ip = request.META.get('REMOTE_ADDR')
    key = f'rate_limit_{client_ip}'
    requests = cache.get(key, 0)
    if requests > 100:  # 100 requests per hour
        return HttpResponseTooManyRequests()
    cache.set(key, requests + 1, 3600)
```

**Warning signs:**
- Security scan: check for hardcoded secrets in git history
- WeChat mini program audit requirements
- OWASP Django security checklist

**Phase to address:** Phase 6 (Deployment)

---

## Moderate Pitfalls

### Pitfall M1: Incorrect Negative Sampling

**What goes wrong:**
Implicit feedback models (NCF, LightGCN) require negative sampling (unobserved = negative). Wrong sampling strategy biases the model.

**How to avoid:**
```python
# Correct negative sampling:
# 1. Sample from items user hasn't interacted with (not all items)
# 2. Keep ratio positive:negative = 1:1 to 1:4
# 3. Re-sample negatives each epoch (dynamic)
# 4. For evaluation: rank ALL items (no sampling)

# WRONG: Static negative sampling
# WRONG: Sampling from all items including positives
# WRONG: Using same negatives for all users
```

**Phase to address:** Phase 2-4 (Model Training)

---

### Pitfall M2: MovieLens Preprocessing Errors

**What goes wrong:**
MovieLens has specific quirks: movie IDs are not continuous, genres are pipe-separated, and some movies have no ratings.

**How to avoid:**
```python
# Common preprocessing mistakes:
# 1. Assuming movie_ids are 1-3883 (they're not—gaps exist)
#    Solution: Remap to continuous 0-indexed IDs

# 2. Not handling movies with zero ratings
#    Solution: Filter out or handle separately

# 3. Genre parsing errors (Action|Adventure split on '|')
#    Solution: movies['genres'].str.split('|')

# 4. Timestamps are Unix epoch seconds, not datetime
#    Solution: pd.to_datetime(ratings['timestamp'], unit='s')

# 5. Not handling duplicates (rare but exist)
#    Solution: ratings.drop_duplicates(['user_id', 'movie_id'])
```

**Phase to address:** Phase 1 (Data Preprocessing)

---

### Pitfall M3: Memory Issues with MovieLens 1M

**What goes wrong:**
Loading 1M ratings into dense matrices causes memory errors. Adjacency matrix for LightGCN is (n_users + n_items)^2 ≈ (6000 + 4000)^2 = 100M entries.

**How to avoid:**
```python
# Memory-efficient practices:
# 1. Use sparse matrices for adjacency
from scipy.sparse import csr_matrix
adj_matrix = csr_matrix((data, (row, col)), shape=(n_nodes, n_nodes))

# 2. Batch processing for evaluation
# Don't materialize full score matrix

# 3. Use DataLoader with batch_size
# Avoid loading full dataset into GPU memory

# 4. For LightGCN: propagate embeddings, not full adjacency
# E^(k+1) = A_norm @ E^(k) is done via sparse multiplication
```

**Phase to address:** Phase 3-4 (Model Training)

---

### Pitfall M4: Metric Misinterpretation

**What goes wrong:**
Precision@10 = 0.25 means only 25% of recommendations are relevant, which is actually decent for recommendation systems. Misinterpreting metrics leads to wrong conclusions.

**How to avoid:**
```markdown
# Context for MovieLens 1M:
# - Random baseline: Precision@10 ≈ 0.01 (0.1%)
# - Popular baseline: Precision@10 ≈ 0.05-0.10
# - Decent model: Precision@10 ≈ 0.15-0.25
# - SOTA: Precision@10 ≈ 0.30-0.35

# NDCG interpretation:
# - Measures ranking quality (higher ranked items should be more relevant)
# - Perfect = 1.0, Random ≈ 0.1-0.2

# Expected results on MovieLens 1M:
# SVD:    Recall@10 ≈ 0.08-0.12, NDCG@10 ≈ 0.15-0.20
# NCF:    Recall@10 ≈ 0.12-0.18, NDCG@10 ≈ 0.20-0.28
# LightGCN: Recall@10 ≈ 0.15-0.22, NDCG@10 ≈ 0.25-0.35
```

**Phase to address:** Phase 5 (Evaluation)

---

## Technical Debt Patterns

Shortcuts that seem reasonable but create long-term problems.

| Shortcut | Immediate Benefit | Long-term Cost | When Acceptable |
|----------|-------------------|----------------|-----------------|
| Skip validation set tuning | Faster experiments | Overfitting to test set, invalid results | Never - always use validation set |
| Use default SVD parameters | Works out of box | Weak baseline makes comparison unfair | Only for initial sanity check, must tune later |
| Load pickle on every request | Simple implementation | API latency >10s, unusable | Only in development, fix before deployment |
| Skip reproducibility setup | Faster start | Cannot reproduce results later | Never - set seeds from day 1 |
| Single random seed | Consistent results | High variance, unreliable conclusions | Never - run 3+ seeds, report mean ± std |
| Use TF 1.x existing code | No migration effort | Deprecated, security issues, no support | Only temporarily, migrate to PyTorch |

---

## Integration Gotchas

Common mistakes when connecting to external services.

| Integration | Common Mistake | Correct Approach |
|-------------|----------------|------------------|
| Surprise (SVD) | Installing wrong package (`pip install surprise` instead of `scikit-surprise`) | `pip install scikit-surprise` |
| PyTorch/CUDA | Using GPU operations without checking availability | Always check `torch.cuda.is_available()` |
| Django + PyTorch | Loading model in view (per request) | Load once at module level with lazy initialization |
| WeChat Mini Program | HTTP instead of HTTPS in production | Use HTTPS with valid certificate |
| SQLite | Using for high-concurrent production | Acceptable for demo, use PostgreSQL if scaling |

---

## Performance Traps

Patterns that work at small scale but fail as usage grows.

| Trap | Symptoms | Prevention | When It Breaks |
|------|----------|------------|----------------|
| Loading pickle on each request | Slow API (10s+ response) | Global model cache | >1 concurrent user |
| Dense adjacency matrix | MemoryError on GPU | Use sparse matrices | LightGCN with >10K items |
| No batching in evaluation | Out of memory during testing | Batch candidate scoring | >1000 items per user |
| Synchronous model inference | Request queue buildup | Use thread pool or async | >5 concurrent requests |
| No caching of popular recommendations | Redundant computation | Cache top-K in memory | Any production use |

---

## Security Mistakes

Domain-specific security issues beyond general web security.

| Mistake | Risk | Prevention |
|---------|------|------------|
| Hardcoded SECRET_KEY in settings.py | Session forgery, code execution | Use environment variable |
| ALLOWED_HOSTS = ['*'] | Host header attacks | Specify exact domains |
| CSRF disabled for all endpoints | Cross-site request forgery | Only disable for token-based API, keep for web views |
| HTTP in production | MITM attacks, credential theft | Use HTTPS with valid certificate |
| No rate limiting | DoS attacks, API abuse | Implement per-IP rate limits |
| Exposing model details in API errors | Information leakage | Generic error messages |

---

## UX Pitfalls

Common user experience mistakes in this domain.

| Pitfall | User Impact | Better Approach |
|---------|-------------|-----------------|
| No loading indicators during recommendation | User thinks app is frozen | Show spinner or "Loading recommendations..." |
| Showing same recommendations repeatedly | User boredom, disengagement | Add randomization or diversity |
| No explanation for recommendations | User distrust | Show "Because you liked X" |
| Cold users get empty/no recommendations | New user frustration | Fallback to popular/trending movies |
| No handling of API failures | App crash or blank screen | Show error message, retry option |

---

## "Looks Done But Isn't" Checklist

Things that appear complete but are missing critical pieces.

- [ ] **Model training:** Often missing validation set evaluation — verify you are not tuning on test set
- [ ] **LightGCN implementation:** Often missing layer aggregation or has wrong activation — verify no ReLU between layers
- [ ] **Data split:** Often has data leakage — verify no user overlap between train/test
- [ ] **Evaluation:** Often uses different K for different models — verify same K (10 or 20) for all
- [ ] **Reproducibility:** Often missing seed setting — verify results are identical across runs with same seed
- [ ] **Django API:** Often loads model per request — verify global model caching
- [ ] **Baselines:** Often not tuned — verify SVD/NCF have hyperparameter search
- [ ] **Error handling:** Often missing API error responses — verify try/except with user-friendly messages

---

## Recovery Strategies

When pitfalls occur despite prevention, how to recover.

| Pitfall | Recovery Cost | Recovery Steps |
|---------|---------------|----------------|
| Data leakage discovered | HIGH | Must re-run all experiments with correct split; previous results invalid |
| LightGCN worse than NCF | MEDIUM | Check implementation: bipartite graph, no activation, layer aggregation, BPR loss |
| Results not reproducible | MEDIUM | Set all random seeds, save exact hyperparameters, retrain with fixed config |
| Model too slow in production | LOW-MEDIUM | Add caching, pre-compute popular items, use thread pool |
| Unfair baseline comparison | MEDIUM | Re-tune all models with same effort, report validation search process |
| Security issues found | LOW | Update settings.py, use env vars, add rate limiting (quick fixes) |
| Out of memory during training | LOW | Reduce batch size, use sparse matrices, reduce embedding dim |

---

## Pitfall-to-Phase Mapping

How roadmap phases should address these pitfalls.

| Pitfall | Prevention Phase | Verification |
|---------|------------------|--------------|
| Data leakage in split | Phase 1 | Check no overlapping users in train/test; verify temporal ordering |
| MovieLens ID errors | Phase 1 | Verify continuous remapped IDs; check genre parsing |
| Reproducibility failure | Phase 2-4 | Run 3 times with same seed; verify identical results |
| Unfair baseline tuning | Phase 2-4 | Document hyperparameter search space for all models; verify same embedding dim |
| Wrong NCF loss | Phase 3 | Verify BPR loss is used, not MSE; check negative sampling |
| Wrong LightGCN implementation | Phase 4 | Verify no activation, bipartite graph, layer aggregation |
| Inconsistent evaluation | Phase 5 | Verify same K, same candidate set, same test set for all models |
| Metric misinterpretation | Phase 5 | Compare with published baselines; verify metrics in expected range |
| Django loading overhead | Phase 6 | Load test with 10 concurrent requests; verify <2s response time |
| Security vulnerabilities | Phase 6 | Run security scan; verify no hardcoded secrets; test HTTPS |
| Cold start failure | Phase 6 | Test with new user (1 rating); verify fallback to popular items |

---

## Early Warning Signs

**During Development (check daily):**
- Metrics seem "too good to be true" (Precision > 0.3) → Data leakage
- LightGCN worse than NCF → Implementation error
- Training loss not decreasing → Learning rate or loss function issue
- GPU memory errors → Batch size too large or sparse matrix issue
- Different results every run → Random seed not set

**Before Thesis Submission:**
- Can reproduce all results from saved checkpoints
- SVD/NCF results match published baselines
- Fair comparison: same embedding dim, proper tuning for all
- Code runs on a fresh environment (tested)
- Django API handles concurrent requests

---

## Sources

- [Towards Data Science: Common Mistakes in Recommender Systems](https://towardsdatascience.com/7-mistakes-every-ml-engineer-needs-to-avoid-when-building-recommender-systems-4ed9f6c0a7f4) [MEDIUM confidence - WebSearch only]
- [LightGCN Paper: He et al., SIGIR 2020](https://arxiv.org/abs/2002.02126) [HIGH confidence - Academic paper]
- [Surprise Library Documentation](https://surprise.readthedocs.io/) [HIGH confidence - Official docs]
- [PyTorch Reproducibility Documentation](https://pytorch.org/docs/stable/notes/randomness.html) [HIGH confidence - Official docs]
- [Recommender Systems Evaluation: Data Leakage](https://medium.com/@joaopamaral/preventing-data-leakage-in-recommender-systems-2a9c8c0449a7) [MEDIUM confidence - WebSearch]
- [Django Security Checklist](https://docs.djangoproject.com/en/4.2/topics/security/) [HIGH confidence - Official docs]
- [CLAUDE.md Project Documentation](D:\pycharm projects\YTCL1003-movierecommend\CLAUDE.md) [HIGH confidence - Project context]

---

*Pitfalls research for: Movie Recommendation System / Model Comparison*
*Researched: 2025-03-21*
