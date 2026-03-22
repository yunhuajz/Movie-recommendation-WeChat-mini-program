# 电影推荐系统毕设改进

## What This Is

基于深度学习的电影推荐系统毕设项目，采用前后端分离架构。核心工作是通过对比实验验证三种推荐算法（SVD、NCF、LightGCN）的性能差异，选择最优模型部署到微信小程序+Django后端系统中。项目同时包含小程序功能增强（类型筛选、排行榜、详情页、推荐历史）。

## Core Value

通过科学对比实验验证 LightGCN 图神经网络在电影推荐任务上的优越性，为毕业论文提供算法创新点和实验数据支撑。

## Requirements

### Validated

- ✓ 基础推荐API（同类型推荐、协同推荐）— existing
- ✓ 微信小程序前端框架 — existing
- ✓ Django后端基础架构 — existing
- ✓ MovieLens 1M数据集预处理 — existing
- ✓ 统一数据加载器与数据集划分（8:1:1）— Phase 1
- ✓ SVD基线模型实现与评估 — Phase 2 (RMSE=1.11, 训练4.5分钟)

### Active

- [ ] NCF深度模型实现与评估
- [ ] LightGCN图神经网络模型实现与评估
- [ ] 模型对比评估（RMSE、Precision@K、Recall@K、NDCG）
- [ ] 最优模型部署到Django后端
- [ ] 小程序功能增强（类型筛选、排行榜、详情页、推荐历史）

### Out of Scope

- 实时推荐（在线学习）— 复杂度超出毕设范围
- 多模态推荐（图像/文本）— 数据集不支持
- 用户登录系统 — 保持简洁，本地存储user_id
- 搜索功能（英文电影名搜索价值低）— 数据集限制
- 收藏功能 — 非核心功能

## Context

### 现有技术栈
- **前端**: 原生微信小程序
- **后端**: Django 2.2 + Python 3.10 + SQLite
- **现有模型**: TensorFlow 1.x 神经网络（需迁移到PyTorch）
- **数据集**: MovieLens 1M（6,040用户，3,883电影，1,000,209评分）

### 技术升级需求
- 从 TensorFlow 1.x 迁移到 PyTorch 2.x
- 统一数据预处理流程
- 构建用户-电影交互图结构（LightGCN需求）

### 学术背景
- LightGCN是2020年SIGIR提出的图神经网络推荐方法
- 预期实验结果: LightGCN > NCF > SVD
- 论文重点章节: 方法对比（第三章）、实验结果（第四章）

## Constraints

- **Timeline**: 1.5-2周完成全部工作
- **Tech Stack**: PyTorch 2.x, Django, WeChat Mini Program
- **Dataset**: 固定使用MovieLens 1M，不引入新数据
- **Compute**: CPU训练（GPU可选加速）
- **Scope**: 三个模型对比 + 最优模型部署 + 功能增强

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| PyTorch 2.x over TensorFlow 1.x | 现代深度学习框架，更好的生态支持 | — Pending |
| LightGCN作为创新点 | 2020前沿方法，图神经网络在推荐领域SOTA | — Pending |
| Coarse-grained phases | 时间紧迫，合并相关任务 | — Pending |
| Deploy only best model | 简化部署，专注对比实验本身 | — Pending |

---
*Last updated: 2026-03-22 after Phase 2 (SVD baseline) completion*
