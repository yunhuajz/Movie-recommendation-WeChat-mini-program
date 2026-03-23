# Roadmap: 电影推荐系统毕设改进

**Project:** 基于深度学习的电影推荐系统模型对比与部署
**Timeline:** 1.5-2周
**Phases:** 7个阶段
**Requirements:** 37个v1需求

---

## Phase Overview

| # | Phase | Goal | Requirements | Est. Time |
|---|-------|------|--------------|-----------|
| 1 | Data Pipeline | Complete | DATA-01~04 | 1天 |
| 2 | SVD Baseline | Complete | SVD-01~04 | 1天 |
| 3 | NCF Model | 实现NCF深度模型并评估 | NCF-01~05 | 1.5天 |
| 4 | LightGCN Model | 实现LightGCN图神经网络并评估 | LIGHT-01~06 | 2天 |
| 5 | Model Comparison | Complete | COMP-01~04 | 1天 |
| 6 | 6/6 | Complete   | 2026-03-22 | 2天 |
| 7 | 7/8 | In Progress|  | 1.5天 |

---

## Phase 1: Data Pipeline

**Goal:** 建立统一的数据加载、划分和评估基础设施，为三个模型提供一致的数据支持。

**Requirements:**
- DATA-01: 统一数据加载器支持 MovieLens 1M 数据集读取
- DATA-02: 用户分层划分训练集/验证集/测试集（8:1:1），防止数据泄露
- DATA-03: 构建用户-电影交互二分图（为 LightGCN 准备）
- DATA-04: 实现统一的评估指标计算工具（RMSE、Precision@K、Recall@K、NDCG@K）

**Success Criteria:**
1. 数据加载器可以正确读取 MovieLens 1M 数据集并解析用户、电影、评分信息
2. 数据集按 8:1:1 比例划分，同一用户的所有评分记录在同一划分中（防止泄露）
3. 交互图结构包含用户节点、电影节点和评分边，支持邻接矩阵生成
4. 评估工具可以对任意模型的预测结果计算四个指标并输出报告

**Key Deliverables:**
- `learning/data/data_loader.py` - MovieLensDataLoader class
- `learning/data/dataset.py` - MovieLensDataset, NCFDataset, LightGCNDataset classes
- `learning/data/splitter.py` - user_level_split with GroupShuffleSplit
- `learning/graph_builder.py` - build_bipartite_graph for PyTorch Geometric
- `learning/evaluator.py` - Unified Evaluator with RMSE, Precision@K, Recall@K, NDCG@K
- `learning/utils/constants.py` - Configuration constants
- `tests/` - pytest test suite for all components

**Plans:**
- [x] 01-PLAN.md - Data Pipeline Implementation (6 waves, 8 tasks)

---

## Phase 2: SVD Baseline

**Status:** Complete (2026-03-22)

**Goal:** 使用 surprise 库实现 SVD 矩阵分解模型，作为对比实验的基线。

**Requirements:**
- SVD-01: 使用 scikit-surprise 实现 SVD 矩阵分解模型
- SVD-02: 在训练集上训练 SVD 模型，验证集调参
- SVD-03: 在测试集上计算所有评估指标并记录
- SVD-04: 导出模型为可部署格式（.pkl）

**Success Criteria:**
1. SVD模型可以在训练集上收敛，验证集RMSE稳定
2. 测试集上输出所有四个指标（RMSE、Precision@10、Recall@10、NDCG@10）
3. 模型保存为可加载的 pickle 文件
4. 训练时间控制在 5 分钟内

**Results:**
- Training time: 272s (4.5 minutes)
- Test RMSE: 1.114
- Test MAE: 0.931
- Precision@10: 0.208
- Recall@10: 0.018
- NDCG@10: 0.209
- Hit Rate@10: 0.767

**Key Deliverables:**
- `learning/models/svd_model.py` - SVD模型实现
- `learning/train_svd.py` - 训练脚本
- `models/svd_model.pkl` - 导出模型
- `results/svd_results.json` - 评估结果

---

## Phase 3: NCF Neural Model

**Goal:** PyTorch 实现 NCF（Neural Collaborative Filtering）模型，验证深度学习在推荐任务上的效果。

**Requirements:**
- NCF-01: PyTorch 实现 NCF 网络（Embedding层 + MLP）
- NCF-02: 实现 BPR 损失函数或二元交叉熵损失
- NCF-03: 在训练集上训练 NCF 模型，验证集调参
- NCF-04: 在测试集上计算所有评估指标并记录
- NCF-05: 导出模型为可部署格式（.pth）

**Success Criteria:**
1. NCF网络包含用户Embedding、物品Embedding和多层感知机
2. 损失函数正确实现，训练过程稳定收敛
3. 测试集指标优于 SVD 基线（特别是 Precision@K 和 Recall@K）
4. 模型保存为 PyTorch state_dict 格式

**Key Deliverables:**
- `learning/models/ncf_model.py` - NCF模型实现
- `learning/train_ncf.py` - 训练脚本
- `models/ncf_model.pth` - 导出模型
- `results/ncf_results.json` - 评估结果

**Plans:**
- [x] 03-01-01-PLAN.md - NCF Model Implementation (Wave 1, 2 tasks)
- [x] 03-02-02-PLAN.md - Training Script and Interface (Wave 2, 3 tasks)
- [x] 03-03-03-PLAN.md - Evaluation and Export (Wave 3, 4 tasks)

---

## Phase 4: LightGCN Model

**Goal:** 实现 LightGCN 图神经网络模型，作为毕设的创新点和核心贡献。

**Requirements:**
- LIGHT-01: 构建用户-物品二分图数据结构
- LIGHT-02: 实现 LightGCN 图卷积层（无激活函数、对称归一化）
- LIGHT-03: 实现层聚合（Layer Aggregation）
- LIGHT-04: 在训练集上训练 LightGCN 模型，验证集调参
- LIGHT-05: 在测试集上计算所有评估指标并记录
- LIGHT-06: 导出模型为可部署格式（.pth）

**Success Criteria:**
1. 正确实现 LightGCN 的核心：去除非线性激活、对称归一化邻接矩阵
2. 支持多层图卷积（默认 3-4 层）和层聚合
3. 测试集指标在所有模型中最优
4. 模型可以导出并支持推理时的用户/电影Embedding获取

**Key Deliverables:**
- `learning/models/lightgcn_model.py` - LightGCN模型实现
- `learning/train_lightgcn.py` - 训练脚本
- `models/lightgcn_model.pth` - 导出模型
- `results/lightgcn_results.json` - 评估结果

---

## Phase 5: Model Comparison

**Status:** Complete (2026-03-22)

**Goal:** 系统对比三个模型的性能，生成论文所需的表格和图表，选择最优模型。

**Requirements:**
- [x] COMP-01: 整理三个模型的所有指标对比表
- [x] COMP-02: 绘制对比图表（柱状图、折线图）
- [x] COMP-03: 进行统计显著性检验（如适用）
- [x] COMP-04: 选择最优模型并记录选择依据

**Success Criteria:**
1. [x] 对比表格包含所有模型在所有指标上的结果
2. [x] 图表清晰展示模型间的性能差异（柱状图对比各指标）
3. [x] 明确指出 NCF 是最优模型，并有数据支撑
4. [x] 生成论文可用的对比图（高分辨率，适合插入论文）

**Results:**

| Model | RMSE | MAE | P@10 | R@10 | NDCG@10 | HR@10 | Time |
|-------|------|-----|------|------|---------|-------|------|
| SVD | 1.114 | 0.931 | 0.208 | 0.018 | 0.209 | 0.767 | 272s |
| **NCF** | **0.971** | **0.776** | **0.237** | **0.022** | **0.241** | **0.790** | **165s** |
| LightGCN | 1.252 | 1.013 | 0.200 | 0.020 | 0.211 | 0.460 | 3936s |

**Best Model: NCF** (weighted score: 1.000, outperforms on all metrics)

**Key Deliverables:**
- `learning/compare_models.py` - 对比脚本（7个函数，674行）
- `results/comparison_table.md` - 完整对比表
- `results/comparison_charts.png` - 300 DPI高清图表（324KB）
- `results/best_model.txt` - NCF选中
- `results/analysis_report.md` - 综合分析报告（200+行）

**Plans:**
- [x] 05-01-PLAN.md - Model Comparison (3 tasks)

## Phase 6: Django Backend

**Goal:** 将最优模型（NCF）部署到 Django 后端，实现功能增强的 API 接口。

**Requirements:**
- API-01: [x] 模型抽象层（Strategy Pattern）统一接口
- API-02: [x] 实现类型筛选 API（/api/movies/genre/<genre>/）
- API-03: [x] 实现热门排行榜 API（/api/movies/top/popular/）
- API-04: [x] 实现评分排行榜 API（/api/movies/top/rating/）
- API-05: [x] 实现电影详情 API（/api/movies/detail/<movie_id>/）
- API-06: [x] 实现推荐历史记录 API（POST /api/recommend/record/）
- API-07: [x] 实现推荐历史查询 API（GET /api/history/recommend/）
- API-08: [x] 全局模型缓存（避免每次请求加载 pickle）
- API-09: [x] 部署 NCF 模型推荐 API

**Success Criteria:**
1. NCF 模型集成到 Django，支持推荐 API 调用
2. 所有新 API 返回正确格式的 JSON 数据
3. 模型在应用启动时加载一次，后续请求使用缓存
4. 推荐历史正确记录到数据库，支持查询和展示

**Key Deliverables:**
- `django/mysite/connTest/models.py` - Movie, Genre, RecommendationHistory models
- `django/mysite/connTest/recommender/` - Recommender module with Strategy Pattern
- `django/mysite/connTest/utils.py` - API response utilities
- `django/mysite/connTest/views.py` - API views (movies, rankings, history)
- `django/mysite/connTest/urls.py` - URL routing for new endpoints
- `django/mysite/connTest/migrations/` - Data migration for MovieLens import

**Plans:**
6/6 plans complete
- [x] 06-02-PLAN.md - Django Models (API-06, API-07)
- [x] 06-03-PLAN.md - MovieLens Data Migration
- [x] 06-04-PLAN.md - API Endpoints (API-02, API-03, API-04, API-05)
- [x] 06-05-PLAN.md - Recommendation History API (API-06, API-07)

---

## Phase 7: WeChat Frontend

**Goal:** 小程序功能增强，支持类型筛选、排行榜、详情页和推荐历史。

**Requirements:**
- [x] UI-01: 首页添加类型筛选器
- [x] UI-02: 首页显示当前使用的模型名称
- [x] UI-03: 新增排行榜页面（热门榜 + 评分榜）
- [x] UI-04: 新增电影详情页面
- [x] UI-05: 新增推荐历史页面
- [x] UI-06: 推荐历史显示使用的模型标签
- [ ] UI-07: 提取硬编码API URL到全局配置 (Gap Closure)
- [ ] UI-08: 添加错误处理回调函数 (Gap Closure)
- [ ] UI-09: 修复潜在的空指针访问和统一API响应处理 (Gap Closure)

**Success Criteria:**
1. 首页可以选择电影类型进行筛选
2. 推荐结果下方显示"基于 NCF 模型推荐"
3. 排行榜页面有两个 Tab：热门榜（评分人数最多）和评分榜（平均分最高）
4. 点击电影进入详情页，显示电影信息和评分统计
5. 推荐历史页面显示历史记录，带模型标签（不同颜色区分）
6. 历史页面支持分页加载和相对时间显示
7. 所有API URL从app.js全局配置读取（Gap Closure: UI-07）
8. 推荐请求失败时显示用户友好的错误提示（Gap Closure: UI-08）
9. 模板渲染安全，不会访问未定义的电影数据（Gap Closure: UI-09）

**Key Deliverables:**
- `wechatdevs/pages/movies/movies.js/wxml/wxss` - 首页更新 (genre filter, model badge, history recording)
- `wechatdevs/pages/rank/` - 排行榜页面
- `wechatdevs/pages/detail/` - 详情页面
- `wechatdevs/pages/history/` - 历史页面 (history.js, history.wxml, history.wxss, history.json)
- `wechatdevs/app.json` - 路由配置更新

**Plans:**
7/8 plans executed
- [x] 07-01-PLAN.md - App Setup: UUID Generation, TabBar Update, New Page Routes (Wave 1, 3 tasks) - covers UI-05
- [x] 07-02-PLAN.md - Homepage Enhancement: Genre Filter, Model Badge, History Recording (Wave 2, 2 tasks) - covers UI-01, UI-02
- [x] 07-03-PLAN.md - Rankings Page: Popular/Top Rated Tabs with WeUI Tabbar (Wave 2, 4 tasks) - covers UI-03
- [x] 07-04-PLAN.md - Movie Detail Page: Title, Year, Genres, Rating Stats (Wave 3, 4 tasks) - covers UI-04
- [x] 07-05-PLAN.md - History Page: Recommendation History with Model Tags (Wave 3, 4 tasks) - covers UI-05, UI-06
- [ ] 07-06-PLAN.md - **Gap Closure**: Extract hardcoded API URLs to global config (Wave 1, 5 tasks) - covers UI-07
- [ ] 07-07-PLAN.md - **Gap Closure**: Add error handlers to recommendation functions (Wave 1, 2 tasks) - covers UI-08
- [ ] 07-08-PLAN.md - **Gap Closure**: Fix undefined access and standardize API response (Wave 1, 2 tasks) - covers UI-09

---

## Dependency Graph

```
Phase 1 (Data Pipeline)
    |
    |→ Phase 2 (SVD)
    |
    |→ Phase 3 (NCF)
    |
    |→ Phase 4 (LightGCN)
            |
            ▼
    ┌──────────────────┐
    │ Phase 5 (Comparison) │
    └──────────────────┘
            |
            |→ Phase 6 (Backend) → Phase 7 (Frontend)
```

**关键路径:** Phase 1 → Phase 4 → Phase 5 → Phase 6 → Phase 7

---

## Timeline

| 日期 | 阶段 | 任务 |
|------|------|------|
| Day 1 | Phase 1 | 数据管道搭建 |
| Day 2 | Phase 2 | SVD 模型实现 |
| Day 3-4 | Phase 3 | NCF 模型实现 |
| Day 5-6 | Phase 4 | LightGCN 模型实现 |
| Day 7 | Phase 5 | 模型对比分析 |
| Day 8-9 | Phase 6 | Django 后端开发 |
| Day 10 | Phase 7 | 小程序前端开发 |

---

## Risk Mitigation

| Risk | Phase | Mitigation |
|------|-------|------------|
| LightGCN训练时间过长 | Phase 4 | 减少 epoch，或使用更小 embedding_dim |
| 模型导出格式不兼容 | Phase 4,6 | 提前验证模型加载和推理 |
| Django内存不足 | Phase 6 | 模型全局缓存，避免重复加载 |
| 小程序审核延迟 | Phase 7 | 使用开发者工具本地演示 |

---

*Updated: 2026-03-23 after Phase 7 Gap Closure planning - 3 plans created (07-06, 07-07, 07-08) to fix code review issues*
