# 电影推荐系统

基于深度学习的电影推荐系统，采用前后端分离架构，包含微信小程序客户端、Django REST API 服务端和基于 MovieLens 1M 数据集训练的神经网络推荐模型。

## 项目架构

```
┌─────────────────┐      ┌──────────────────┐      ┌─────────────────┐
│   微信小程序    │◄────►│   Django API     │◄────►│   推荐模型引擎   │
│   (前端展示)    │      │   (业务逻辑层)    │      │   (数据处理层)   │
└─────────────────┘      └──────────────────┘      └─────────────────┘
```

## 技术栈

- **前端**: 微信小程序 (原生)
- **后端**: Django 4.2 + Django REST Framework
- **推荐算法**: PyTorch + NCF (Neural Collaborative Filtering) + LightGCN
- **数据库**: SQLite (开发) / PostgreSQL (生产推荐)
- **数据集**: MovieLens 1M (6,040 用户, 3,706 电影, 1,000,209 评分数)

## 核心功能

1. **随机电影展示** - 首页展示 5 部随机电影
2. **同类型推荐** - 基于电影特征相似度推荐
3. **协同过滤推荐** - 基于"看过这个的人还喜欢"
4. **排行榜** - 热门电影、高分电影
5. **推荐历史** - 查看用户的推荐记录

## 注意事项

### 大文件处理
由于 GitHub 文件大小限制（100MB），以下缓存/日志文件已从仓库中排除：
- `*.p` - 数据预处理缓存文件（运行时自动生成）
- `learning/runs/` - TensorBoard 训练日志

这些文件不影响核心功能，首次运行数据处理时会自动重新生成。

## 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd YTCL1003-movierecommend
```

### 2. 环境配置

详见 [SETUP.md](./SETUP.md)

### 3. 启动服务

**方式一: 使用脚本 (推荐)**
```bash
python run_server.py
```

**方式二: 手动启动**
```bash
python django/mysite/manage.py runserver 0.0.0.0:8080
```

### 4. 配置微信小程序

1. 打开微信开发者工具
2. 导入项目 `wechatdevs` 目录
3. 修改 `wechatdevs/app.js` 中的 `apiBaseUrl` 为你的服务器地址
4. 编译并预览

## 项目结构

```
.
├── wechatdevs/          # 微信小程序前端
│   ├── app.js           # 小程序入口
│   ├── pages/           # 页面目录
│   │   ├── movies/      # 首页推荐
│   │   ├── rank/        # 排行榜
│   │   ├── history/     # 推荐历史
│   │   └── detail/      # 电影详情
│   └── utils/           # 工具函数
│
├── django/mysite/       # Django 后端
│   ├── connTest/        # 推荐 API 应用
│   │   ├── views.py     # API 视图
│   │   ├── models.py    # 数据模型
│   │   └── recommender/ # 推荐器模块
│   └── manage.py        # Django 管理脚本
│
├── learning/            # 机器学习模型
│   ├── models/          # 模型定义 (NCF, LightGCN, SVD)
│   ├── data/            # 数据加载器
│   └── Final.ipynb      # 模型训练 notebook
│
├── models/              # 预训练模型文件
│   ├── ncf_model.pth    # NCF 模型
│   └── lightgcn_model.pth # LightGCN 模型
│
├── run_server.py        # 服务器启动脚本
├── stop_server.py       # 服务器停止脚本
├── requirements.txt     # Python 依赖
└── README.md            # 项目说明
```

## API 接口

| 端点 | 方法 | 说明 |
|------|------|------|
| `/connTest/get_rand_movies/` | GET | 获取5部随机电影 |
| `/connTest/post_st_movies/` | POST | 同类型电影推荐 |
| `/connTest/post_of_movies/` | POST | 协同过滤推荐 |
| `/api/movies/top/popular/` | GET | 热门排行榜 |
| `/api/movies/top/rating/` | GET | 高分排行榜 |
| `/api/history/recommend/` | GET | 推荐历史 |

## 推荐算法

### NCF (Neural Collaborative Filtering)
- 结合 GMF (广义矩阵分解) 和 MLP (多层感知机)
- 预测评分范围: 1-5
- 特征维度: 200

### LightGCN
- 轻量级图卷积网络
- 仅使用邻域聚合，无特征变换
- 适合大规模图数据

## 开发团队

- 项目代号: YTCL1003
- 性质: 教育/学习项目

## 许可证

MIT License
