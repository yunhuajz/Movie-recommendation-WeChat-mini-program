# Model Comparison Analysis Report

## Executive Summary

This report presents a comprehensive comparison of three recommendation models trained on the MovieLens 1M dataset:
- **SVD** (Singular Value Decomposition) - Traditional matrix factorization baseline
- **NCF** (Neural Collaborative Filtering) - Deep learning approach with GMF and MLP branches
- **LightGCN** (Light Graph Convolutional Network) - Graph neural network approach

**Key Finding:** NCF demonstrates superior performance across all evaluation metrics and is recommended for deployment.

**Final Ranking:** NCF (1.000) > SVD (0.338) > LightGCN (0.104)

---

## Detailed Metric Comparison

### 1. Prediction Accuracy Metrics

| Model | RMSE | MAE | vs SVD (RMSE) |
|-------|------|-----|---------------|
| SVD | 1.1141 | 0.9306 | Baseline |
| NCF | 0.9712 | 0.7759 | -12.8% |
| LightGCN | 1.2518 | 1.0130 | +12.4% |

**Analysis:** NCF achieves the lowest prediction errors, with RMSE of 0.9712 representing a 12.8% improvement over the SVD baseline. LightGCN shows higher error rates, possibly due to the MSE loss function not being optimal for the graph-based approach.

### 2. Ranking Quality Metrics

| Model | Precision@10 | Recall@10 | NDCG@10 | Hit Rate@10 |
|-------|--------------|-----------|---------|-------------|
| SVD | 0.2081 | 0.0180 | 0.2092 | 0.7666 |
| NCF | 0.2374 | 0.0216 | 0.2409 | 0.7897 |
| LightGCN | 0.2005 | 0.0203 | 0.2107 | 0.4603 |

**Analysis:** NCF consistently outperforms both baselines on all ranking metrics. Notably, NCF achieves 79.0% hit rate, meaning it successfully recommends relevant items to 79.0% of users, compared to 46.0% for LightGCN.

### 3. Training Efficiency

| Model | Training Time | Relative Speed |
|-------|---------------|----------------|
| SVD | 272.3s | 1.0x (baseline) |
| NCF | 164.5s | 1.7x faster |
| LightGCN | 3936.2s | 14.5x slower |

**Analysis:** NCF not only achieves the best accuracy but also trains the fastest (164.5s), making it the most efficient choice. LightGCN requires significantly more training time (3936s) without corresponding accuracy benefits.

---

## Model Performance Analysis

### SVD (Matrix Factorization Baseline)

**Strengths:**
- Simple, interpretable model
- Reasonable performance across all metrics
- Fast enough training time (272s)
- Well-understood algorithm with theoretical foundations

**Weaknesses:**
- Linear model limitations - cannot capture complex user-item interactions
- Lower ranking quality compared to neural approaches
- Fixed latent factor representation

### NCF (Neural Collaborative Filtering)

**Strengths:**
- **Best overall performance** on all 6 metrics
- Combines GMF (generalized matrix factorization) and MLP (multi-layer perceptron) for both linear and non-linear modeling
- Fastest training time (165s)
- Excellent balance of accuracy and efficiency
- Demonstrates the value of deep learning for recommendation

**Weaknesses:**
- Requires careful hyperparameter tuning
- More complex architecture than SVD
- Less interpretable than matrix factorization

### LightGCN (Graph Neural Network)

**Strengths:**
- Graph-based approach naturally models user-item interactions
- No feature transformation (lightweight design)
- Symmetric normalization captures collaborative signals
- Novel architecture suitable for citation networks and similar domains

**Weaknesses:**
- **Underperforms on this dataset** - likely due to MSE loss being suboptimal for graph-based learning
- Extremely long training time (3936s, 24x slower than NCF)
- Lower hit rate (46.0%) limits practical utility
- May require BPR loss or other ranking-based objectives for better performance

---

## Statistical Analysis

### Weighted Scoring Methodology

To determine the overall best model, we calculated weighted scores using the following weights:
- RMSE: 20% (prediction accuracy)
- MAE: 20% (prediction accuracy)
- Precision@10: 15% (ranking quality)
- Recall@10: 15% (ranking coverage)
- NDCG@10: 15% (ranking quality with position weighting)
- Hit Rate@10: 15% (practical utility)

Each metric was normalized to [0, 1] scale (inverted for error metrics) before weighting.

### Results

| Model | Weighted Score | Rank |
|-------|----------------|------|
| NCF | 1.0000 | 1 |
| SVD | 0.3380 | 2 |
| LightGCN | 0.1042 | 3 |

### Limitations

**Statistical Significance:** While the performance differences are clear, formal statistical significance testing (e.g., paired t-test) requires per-user or per-fold metrics that are not available from the current evaluation output. Future work should:
1. Implement k-fold cross-validation with statistical testing
2. Calculate confidence intervals for each metric
3. Perform pairwise significance tests between models

**Dataset Considerations:** Results are specific to the MovieLens 1M dataset and may not generalize to other domains or sparser datasets.

---

## Selection Rationale

**Selected Model: NCF**

NCF is selected as the best model with a weighted score of 1.000. It outperforms other models on 6/6 metrics and provides the best balance of prediction accuracy (RMSE: 0.971, MAE: 0.776) and ranking quality (NDCG@10: 0.241, Hit Rate@10: 0.790). Additionally, NCF has the fastest training time (164.5s), making it practical for deployment.

### Why NCF over LightGCN?

Despite LightGCN being a more recent and theoretically promising approach, NCF outperforms it in this experiment for several reasons:

1. **Loss Function Mismatch:** LightGCN was trained with MSE loss, which optimizes for rating prediction rather than ranking. Graph-based models typically perform better with BPR or margin-based ranking losses.

2. **Dataset Characteristics:** MovieLens 1M is relatively dense compared to many real-world recommendation scenarios. LightGCN's advantages may be more apparent on sparser graphs.

3. **Training Efficiency:** NCF trains 24x faster while achieving superior results, making it more practical for experimentation and deployment.

### Why NCF over SVD?

NCF's neural architecture enables it to learn non-linear user-item interactions that SVD's linear factorization cannot capture. This is demonstrated by NCF's superior performance on all metrics, particularly ranking quality (NDCG@10: 0.2409 vs 0.2092).

---

## Conclusion and Recommendations

### For Deployment

**NCF is recommended** as the production model based on:
1. Superior performance across all metrics
2. Fastest training time
3. Proven architecture (NeuMF) with strong theoretical foundation
4. PyTorch implementation enables easy integration

### For Future Work

1. **LightGCN Optimization:** Retrain LightGCN with BPR loss or other ranking-based objectives to better leverage its graph structure
2. **Hybrid Approach:** Combine NCF's strength with LightGCN's graph modeling through ensemble methods
3. **Hyperparameter Tuning:** Further optimize embedding dimensions and MLP layer sizes for NCF
4. **Statistical Testing:** Implement cross-validation with significance testing for more rigorous evaluation
5. **Cold Start Analysis:** Evaluate model performance on users with few ratings

### Thesis Contributions

This comparison validates that:
1. Deep learning approaches (NCF) outperform traditional matrix factorization (SVD) for movie recommendation
2. Graph neural networks require careful loss function selection to realize their potential
3. Model selection should balance accuracy, efficiency, and practical deployment considerations

---

*Report generated: 2026-03-22 21:08:53*
