# Model Comparison Table

## Performance Metrics

| Model | RMSE | MAE | Precision@10 | Recall@10 | NDCG@10 | Hit Rate@10 | Training Time |
|-------|------|-----|--------------|-----------|---------|-------------|---------------|
| SVD | 1.1141 | 0.9306 | 0.2081 | 0.0180 | 0.2092 | 0.7666 | 272.3s |
| NCF | **0.9712** | **0.7759** | **0.2374** | **0.0216** | **0.2409** | **0.7897** | 164.5s |
| LightGCN | 1.2518 | 1.0130 | 0.2005 | 0.0203 | 0.2107 | 0.4603 | 3936.2s |

## Relative Improvement vs SVD Baseline

| Model | RMSE | MAE | Precision@10 | Recall@10 | NDCG@10 | Hit Rate@10 |
|-------|------|-----|--------------|-----------|---------|-------------|
| NCF | -12.8% | -16.6% | +14.1% | +19.6% | +15.1% | +3.0% |
| LightGCN | +12.4% | +8.8% | -3.7% | +12.7% | +0.7% | -40.0% |

## Summary

- **Best RMSE**: NCF (12.8% improvement over SVD)
- **Best MAE**: NCF (16.6% improvement over SVD)
- **Best Precision@10**: NCF (14.1% improvement over SVD)
- **Best Recall@10**: NCF (19.6% improvement over SVD)
- **Best NDCG@10**: NCF (15.1% improvement over SVD)
- **Best Hit Rate@10**: NCF (3.0% improvement over SVD)
- **Fastest Training**: NCF (164s, 40% faster than SVD)