# MomentVault

> 基于 FastAPI + Vue 3 的个人影像收藏馆 — 支持私密相册、图片/视频管理、分类与标签

**开箱即用**：克隆 → 安装依赖 → 启动，无需额外配置即可体验所有功能。

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Vue](https://img.shields.io/badge/Vue-3.5+-42B883?style=flat&logo=vue.js&logoColor=white)](https://vuejs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat)](LICENSE)
[![CI](https://github.com/dongliang-tech/MomentVault/actions/workflows/ci.yml/badge.svg)](https://github.com/dongliang-tech/MomentVault/actions/workflows/ci.yml)

## 功能特性

### 媒体管理
- **多格式支持** — 图片 (JPG, PNG, GIF, WebP, BMP, SVG) 和视频 (MP4, MOV, AVI, MKV, WebM, WMV, FLV)
- **缩略图自动生成** — 图片缩略图 (Pillow) 和视频预览图 (MoviePy)
- **EXIF 自动修正** — 上传时自动修正图片旋转方向
- **收藏功能** — 一键收藏喜欢的照片和视频

### 组织与检索
- **分类管理** — 创建/编辑/删除分类，支持拖拽上传封面，自定义排序
- **标签系统** — 为媒体文件打标签，支持按标签筛选
- **搜索筛选** — 按关键词、分类、标签、媒体类型搜索

### 安全与体验
- **私密相册** — 支持为相册设置密码保护，密码输入后 30 分钟内免重复验证
- **JWT 认证** — 管理员后台安全登录，7 天有效期
- **防暴力破解** — 登录和相册密码均有 5 次尝试锁定机制
- **双端界面** — 前台展示（浏览模式）+ 后台管理（管理面板）
- **批量操作** — 批量下载 (ZIP)、移动、编辑、删除
- **响应式布局** — 适配桌面与移动设备

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | [Vue 3](https://vuejs.org/) + [Vite](https://vite.dev/) + [Pinia](https://pinia.vuejs.org/) + [Vue Router](https://router.vuejs.org/) + [Element Plus](https://element-plus.org/) |
| 后端 | [FastAPI](https://fastapi.tiangolo.com/) + [SQLAlchemy](https://www.sqlalchemy.org/) + SQLite |
| 媒体处理 | [Pillow](https://pillow.readthedocs.io/) (图片缩略图) + [MoviePy](https://github.com/Zulko/moviepy) (视频预览) |
| 认证 | [PyJWT](https://github.com/jpadilla/pyjwt) |

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+

### 1. 克隆并安装

```bash
git clone https://github.com/dongliang-tech/momentvault.git
cd momentvault

# 后端
cd backend && pip install -r requirements.txt && cd ..

# 前端
cd frontend && npm install && cd ..
```

### 2. 启动

```bash
# 一键启动（推荐）
chmod +x start.sh && ./start.sh

# 或分别启动
cd backend && python3 main.py          # 终端 1 — http://localhost:8000
cd frontend && npm run dev             # 终端 2 — http://localhost:3000
```

> 数据库和示例数据会自动初始化。默认管理员账号：`admin` / `admin123`

### 访问地址

| 地址 | 说明 |
|------|------|
| http://localhost:3000 | 前台首页 |
| http://localhost:3000/admin | 后台管理 |
| http://localhost:8000/docs | API 文档 |

## 截图

| 前台 | 后台 |
|------|------|
| ![电脑前端](docs/screenshots/电脑前端页面.png) 分类网格展示 | ![管理页面](docs/screenshots/管理页面.png) 仪表盘与分类管理 |
| ![手机端](docs/screenshots/手机前段页面.jpg) 移动端浏览 | ![登录页面](docs/screenshots/登录页面.png) 管理员登录 |

## 生产环境部署

### 安全配置

生产环境前请务必通过环境变量修改默认凭据：

```bash
export ADMIN_USERNAME="your-admin-username"
export ADMIN_PASSWORD="your-strong-password"
export SECRET_KEY="your-random-secret-key-here"
```

### 部署

```bash
cd frontend && npm run build
```

将 `frontend/dist` 部署到 Nginx / Apache / CDN，并反向代理 `/api` 到后端 FastAPI 服务。

生产环境需修改 `backend/main.py` 中的 CORS 配置：

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-domain.com"],
    ...
)
```

## 项目结构

```
momentvault/
├── backend/                  # FastAPI 后端
│   ├── config.py             # 配置（支持环境变量）
│   ├── database.py           # 数据库引擎与连接
│   ├── main.py               # 应用入口
│   ├── models.py             # 数据模型
│   ├── routes.py             # API 路由
│   └── requirements.txt      # Python 依赖
├── frontend/                 # Vue 3 前端
│   ├── src/
│   │   ├── api/              # API 请求封装
│   │   ├── layouts/          # 页面布局
│   │   ├── router/           # 路由配置
│   │   ├── stores/           # Pinia 状态管理
│   │   ├── views/            # 页面组件
│   │   │   ├── admin/        # 后台管理
│   │   │   └── gallery/      # 前台展示
│   │   ├── App.vue           # 根组件
│   │   ├── main.js           # 入口
│   │   └── style.css         # 全局样式
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── docs/screenshots/         # 截图资源
├── .github/workflows/ci.yml  # CI 配置
├── .gitignore
├── start.sh                  # 一键启动脚本
├── LICENSE
└── README.md
```

## 开发说明

- **数据库**：使用 SQLite，文件位于根目录 `gallery.db`（已 `.gitignore`）
- **媒体文件**：上传后存放在 `uploads/` 目录（已 `.gitignore`）
- **开发代理**：前端 Vite 开发服务器自动代理 `/api` 和 `/uploads` 到后端 `localhost:8000`
- **生产数据库**：建议切换为 PostgreSQL，修改 `backend/config.py` 中的 `DATABASE_URL`

## 贡献

欢迎提交 Issue 和 Pull Request！

提交 PR 前请确保：

1. 代码风格与现有代码保持一致
2. 后端修改后运行 `python3 main.py` 确认服务正常启动
3. 前端修改后运行 `npm run build` 确认构建无报错

## 许可证

[MIT](LICENSE) © 2026 MomentVault