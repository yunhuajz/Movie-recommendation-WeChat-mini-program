# Requirements: 电影推荐系统毕设改进

**Defined:** 2025-03-21
**Core Value:** 通过科学对比实验验证 LightGCN 图神经网络在电影推荐任务上的优越性，为毕业论文提供算法创新点和实验数据支撑。

## v1 Requirements

### Data Pipeline (DATA)

- [ ] **DATA-01**: 统一数据加载器支持 MovieLens 1M 数据集读取
- [ ] **DATA-02**: 用户分层划分训练集/验证集/测试集（8:1:1），防止数据泄露
- [ ] **DATA-03**: 构建用户-电影交互二分图（为 LightGCN 准备）
- [ ] **DATA-04**: 实现统一的评估指标计算工具（RMSE、Precision@K、Recall@K、NDCG@K）

### SVD Baseline Model (SVD)

- [ ] **SVD-01**: 使用 scikit-surprise 实现 SVD 矩阵分解模型
- [ ] **SVD-02**: 在训练集上训练 SVD 模型，验证集调参
- [ ] **SVD-03**: 在测试集上计算所有评估指标并记录
- [ ] **SVD-04**: 导出模型为可部署格式（.pkl）

### NCF Neural Model (NCF)

- [ ] **NCF-01**: PyTorch 实现 NCF 网络（Embedding层 + MLP）
- [ ] **NCF-02**: 实现 MSE 损失函数用于评分预测（与SVD公平对比）
- [ ] **NCF-03**: 在训练集上训练 NCF 模型，验证集调参
- [ ] **NCF-04**: 在测试集上计算所有评估指标并记录
- [ ] **NCF-05**: 导出模型为可部署格式（.pth）

### LightGCN Graph Model (LIGHT)

- [ ] **LIGHT-01**: 构建用户-物品二分图数据结构
- [ ] **LIGHT-02**: 实现 LightGCN 图卷积层（无激活函数、对称归一化）
- [ ] **LIGHT-03**: 实现层聚合（Layer Aggregation）
- [ ] **LIGHT-04**: 在训练集上训练 LightGCN 模型，验证集调参
- [ ] **LIGHT-05**: 在测试集上计算所有评估指标并记录
- [ ] **LIGHT-06**: 导出模型为可部署格式（.pth）

### Model Comparison (COMP)

- [ ] **COMP-01**: 整理三个模型的所有指标对比表
- [ ] **COMP-02**: 绘制对比图表（柱状图、折线图）
- [ ] **COMP-03**: 进行统计显著性检验（如适用）
- [ ] **COMP-04**: 选择最优模型并记录选择依据

### Django Backend API (API)

- [ ] **API-01**: 模型抽象层（Strategy Pattern）统一接口
- [x] **API-02**: 实现类型筛选 API（/api/movies/genre/<genre>/）
- [x] **API-03**: 实现热门排行榜 API（/api/movies/top/popular/）
- [x] **API-04**: 实现评分排行榜 API（/api/movies/top/rating/）
- [x] **API-05**: 实现电影详情 API（/api/movies/detail/<movie_id>/）
- [ ] **API-06**: 实现推荐历史记录 API（POST /api/recommend/record/）
- [ ] **API-07**: 实现推荐历史查询 API（GET /api/history/recommend/）
- [ ] **API-08**: 全局模型缓存（避免每次请求加载 pickle）
- [x] **API-09**: 部署最优模型推荐 API

### WeChat Mini Program Frontend (UI)

- [ ] **UI-01**: 首页添加类型筛选器
- [ ] **UI-02**: 首页显示当前使用的模型名称
- [ ] **UI-03**: 新增排行榜页面（热门榜 + 评分榜）
- [ ] **UI-04**: 新增电影详情页面
- [x] **UI-05**: 新增推荐历史页面
- [ ] **UI-06**: 推荐历史显示使用的模型标签

## v2 Requirements (Deferred)

### Advanced Features

- **SEARCH-01**: 电影搜索功能（英文名称模糊查询）
- **FAV-01**: 用户收藏功能
- **RATE-01**: 用户评分提交功能
- **REALTIME-01**: 实时推荐（在线学习）

## Out of Scope

| Feature | Reason |
|---------|--------|
| 用户登录系统 | 保持简洁，使用本地存储 user_id |
| 搜索功能 | 英文电影名搜索价值低，数据集限制 |
| 收藏功能 | 非核心功能，分散开发注意力 |
| 用户评分提交 | 影响数据集可复现性 |
| 实时在线学习 | 复杂度过高，超出毕设范围 |
| 多模态推荐（图像/文本） | 数据集不包含海报、简介 |
| 社交功能 | 无用户画像数据支持 |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| DATA-01 | Phase 1 | Pending |
| DATA-02 | Phase 1 | Pending |
| DATA-03 | Phase 1 | Pending |
| DATA-04 | Phase 1 | Pending |
| SVD-01 | Phase 2 | Pending |
| SVD-02 | Phase 2 | Pending |
| SVD-03 | Phase 2 | Pending |
| SVD-04 | Phase 2 | Pending |
| NCF-01 | Phase 3 | Pending |
| NCF-02 | Phase 3 | Pending |
| NCF-03 | Phase 3 | Pending |
| NCF-04 | Phase 3 | Pending |
| NCF-05 | Phase 3 | Pending |
| LIGHT-01 | Phase 4 | Pending |
| LIGHT-02 | Phase 4 | Pending |
| LIGHT-03 | Phase 4 | Pending |
| LIGHT-04 | Phase 4 | Pending |
| LIGHT-05 | Phase 4 | Pending |
| LIGHT-06 | Phase 4 | Pending |
| COMP-01 | Phase 5 | Pending |
| COMP-02 | Phase 5 | Pending |
| COMP-03 | Phase 5 | Pending |
| COMP-04 | Phase 5 | Pending |
| API-01 | Phase 6 | Pending |
| API-02 | Phase 6 | Complete |
| API-03 | Phase 6 | Complete |
| API-04 | Phase 6 | Complete |
| API-05 | Phase 6 | Complete |
| API-06 | Phase 6 | Pending |
| API-07 | Phase 6 | Pending |
| API-08 | Phase 6 | Pending |
| API-09 | Phase 6 | Complete |
| UI-01 | Phase 7 | Pending |
| UI-02 | Phase 7 | Pending |
| UI-03 | Phase 7 | Pending |
| UI-04 | Phase 7 | Pending |
| UI-05 | Phase 7 | Complete |
| UI-06 | Phase 7 | Pending |

**Coverage:**
- v1 requirements: 37 total
- Mapped to phases: 0 ⚠️
- Unmapped: 37

---
*Requirements defined: 2025-03-21*
*Last updated: 2025-03-21 after initial definition*
