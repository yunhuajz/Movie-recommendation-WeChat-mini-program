# 环境配置指南

## 系统要求

- Python 3.9+
- Windows 10/11 或 Linux/macOS
- 微信开发者工具 (用于小程序开发)
- 约 2GB 磁盘空间 (包含数据集和模型文件)

## 安装步骤

### 1. 安装 Python

确保 Python 3.9 或更高版本已安装:

```bash
python --version
```

### 2. 创建虚拟环境 (推荐)

**使用 conda:**
```bash
conda create -n torch python=3.9
conda activate torch
```

**使用 venv:**
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate
```

### 3. 安装依赖

**方式一: 使用安装脚本 (推荐)**
```bash
python install.py
```

**方式二: 手动安装**
```bash
pip install -r requirements.txt
```

### 4. 数据库初始化

```bash
cd django/mysite
python manage.py migrate
```

### 5. 导入 MovieLens 数据 (可选)

```bash
python manage.py shell
# 在 shell 中执行:
from connTest.management.commands.import_movielens import Command
cmd = Command()
cmd.handle()
```

或者使用已提供的数据库文件 `db.sqlite3`。

### 6. 验证安装

```bash
# 启动 Django 服务器
python run_server.py

# 测试 API
curl http://127.0.0.1:8080/connTest/get_rand_movies/
```

## 微信小程序配置

1. 下载并安装 [微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)

2. 打开微信开发者工具，选择"导入项目"

3. 选择 `wechatdevs` 目录

4. 修改 API 地址:
   - 打开 `wechatdevs/app.js`
   - 修改 `apiBaseUrl`:
   ```javascript
   globalData: {
     apiBaseUrl: 'http://127.0.0.1:8080/connTest'
   }
   ```

5. 点击"编译"按钮运行

## 常见问题

### 1. 端口被占用

```bash
# 查看端口占用
netstat -ano | findstr :8080

# 或使用提供的脚本
python stop_server.py
```

### 2. 缺少模型文件

确保 `models/` 目录包含:
- `ncf_model.pth` - NCF 模型 (约 6MB)
- `lightgcn_model.pth` - LightGCN 模型 (约 5MB)

### 3. 数据集问题

确保 `learning/ml-1m/` 目录包含:
- `movies.dat` - 电影信息
- `ratings.dat` - 评分数据
- `users.dat` - 用户信息

### 4. 缺少缓存文件 (.p 文件)

**注意**: 由于 GitHub 文件大小限制（100MB），以下缓存文件未包含在仓库中，但会在首次运行数据处理时自动生成：
- `preprocess.p` - 预处理数据缓存
- `movie_matrics.p` - 电影特征矩阵缓存
- `users_matrics.p` - 用户特征矩阵缓存

如果运行时报错缺少这些文件，请运行数据预处理脚本（从 `learning/` 目录下的 notebook 或脚本运行数据加载流程）。

### 4. CORS 跨域问题

Django 已配置 CORS，如果遇到跨域问题，检查:
- `mysite/settings.py` 中的 `CORS_ALLOW_ALL_ORIGINS = True`
- 小程序开发者工具详情设置中勾选"不校验合法域名"

## 生产环境部署

### 1. 修改 Django 配置

编辑 `django/mysite/mysite/settings.py`:

```python
DEBUG = False
ALLOWED_HOSTS = ['your-domain.com']

# 使用更强的 SECRET_KEY
SECRET_KEY = 'your-secret-key-here'
```

### 2. 收集静态文件

```bash
python manage.py collectstatic
```

### 3. 使用 Gunicorn/uWSGI

```bash
# 使用 Gunicorn
gunicorn mysite.wsgi:application -b 0.0.0.0:8000

# 或使用 uWSGI
uwsgi --ini uwsgi.ini
```

### 4. HTTPS 配置

微信小程序生产环境需要 HTTPS:
- 配置 Nginx 反向代理
- 申请 SSL 证书
- 修改小程序 `apiBaseUrl` 为 HTTPS 地址

## 依赖列表

详见 [requirements.txt](./requirements.txt)

核心依赖:
- Django 4.2 - Web 框架
- PyTorch 2.0+ - 深度学习
- NumPy/Pandas - 数据处理
- scikit-learn - 机器学习工具

## 联系支持

如有问题，请提交 Issue 或联系项目维护者。
