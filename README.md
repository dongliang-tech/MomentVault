# MomentVault

> 基于 FastAPI + Vue 3 的个人影像收藏馆 — 支持私密相册、图片/视频管理、分类与标签

**开箱即用**：克隆 → 安装依赖 → 启动，三步即可在本地运行完整的前后端服务。内置示例数据，无需额外配置即可体验所有功能。

---

## 功能特性

- **私密相册** — 支持为相册设置密码保护，密码输入后 30 分钟内免重复验证
- **多格式支持** — 图片 (JPG, PNG, GIF, WebP, BMP, SVG) 和视频 (MP4, MOV, AVI, MKV, WebM, WMV, FLV)
- **分类管理** — 创建/编辑/删除分类，支持拖拽上传封面，自定义排序
- **标签系统** — 为媒体文件打标签，支持按标签筛选
- **收藏功能** — 一键收藏喜欢的照片和视频
- **搜索筛选** — 按关键词、分类、标签、媒体类型搜索
- **批量操作** — 批量下载 (ZIP打包)、移动、编辑、删除
- **双端界面** — 前台展示（浏览模式）+ 后台管理（管理面板）
- **JWT 认证** — 管理员后台安全登录，7天有效期
- **防暴力破解** — 登录和相册密码均有5次尝试锁定机制
- **缩略图自动生成** — 图片缩略图 (Pillow) 和视频预览图 (MoviePy)
- **EXIF 自动修正** — 上传时自动修正图片旋转方向
- **响应式布局** — 适配桌面与移动设备

---

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + Vite + Pinia + Vue Router + Element Plus + Axios |
| 后端 | FastAPI + SQLAlchemy + SQLite |
| 媒体处理 | Pillow (图片缩略图) + MoviePy (视频预览) |
| 认证 | JWT (PyJWT) |

---

## 快速开始

> 只需 5 分钟，无需数据库配置、无需注册账号，开箱即用。

### 环境要求

- Python 3.10+
- Node.js 18+

### 1. 克隆项目

```bash
git clone https://github.com/your-username/momentvault.git
cd momentvault
```

### 2. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 3. 安装前端依赖

```bash
cd frontend
npm install
```

### 4. 初始化数据库

```bash
cd backend
python3 -c "from database import init_db; init_db()"
```

### 5. 一键启动

```bash
chmod +x start.sh
./start.sh
```

或分别启动：

**后端**（终端 1）：
```bash
cd backend
python3 main.py
```
后端运行在 http://localhost:8000

**前端**（终端 2）：
```bash
cd frontend
npm run dev
```
前端运行在 http://localhost:3000

### 6. 访问

- **前台首页**: http://localhost:3000
- **后台管理**: http://localhost:3000/admin
- **API 文档**: http://localhost:8000/docs

### 默认管理员账号

> **开发环境默认凭据，生产环境请务必修改！**

- 用户名: `admin`
- 密码: `admin123`

---

## 生产环境部署

### 安全配置

生产环境前请务必修改以下配置（通过环境变量）：

```bash
export ADMIN_USERNAME="your-admin-username"
export ADMIN_PASSWORD="your-strong-password"
export SECRET_KEY="your-random-secret-key-here"
```

### CORS 限制

默认 CORS 配置允许所有来源 (`allow_origins=["*"]`)。生产环境请修改 [main.py](backend/main.py) 中的 `allow_origins` 为具体的前端域名：

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-domain.com"],
    ...
)
```

### 构建前端

```bash
cd frontend
npm run build
```

将 `frontend/dist` 目录中的静态文件部署到 Nginx 或其他 Web 服务器，并配置反向代理到后端 API。

---

## 环境变量

可以通过设置环境变量覆盖默认配置：

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `ADMIN_USERNAME` | 管理员用户名 | `admin` |
| `ADMIN_PASSWORD` | 管理员密码 | `admin123` |
| `SECRET_KEY` | JWT 签名密钥 | `change-me-in-production` |

---

## 项目结构

```
momentvault/
├── backend/
│   ├── config.py          # 配置文件（环境变量）
│   ├── database.py        # 数据库连接
│   ├── main.py            # FastAPI 入口
│   ├── models.py          # 数据模型
│   ├── routes.py          # API 路由
│   └── requirements.txt   # Python 依赖
├── frontend/
│   ├── src/
│   │   ├── api/           # API 调用层
│   │   ├── layouts/       # 布局组件
│   │   ├── router/        # 路由配置
│   │   ├── stores/        # Pinia 状态管理
│   │   ├── views/         # 页面组件
│   │   │   ├── admin/     # 后台管理页面
│   │   │   └── gallery/   # 前台展示页面
│   │   ├── App.vue        # 根组件
│   │   ├── main.js        # 入口文件
│   │   └── style.css      # 全局样式
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── uploads/               # 上传文件目录（gitignore）
├── gallery.db             # SQLite 数据库（gitignore）
├── .github/
│   └── workflows/
│       └── ci.yml         # CI 配置
├── .gitignore
├── start.sh
├── LICENSE
└── README.md
```

---

## 开发说明

- 数据库使用 SQLite，文件位于项目根目录 `gallery.db`
  - 项目包含一个开发测试数据库，内置示例标签和分类
  - **生产环境**：建议使用 PostgreSQL，修改 `config.py` 中的 `DATABASE_URL` 配置
- 前端开发服务器代理 `/api` 和 `/uploads` 到后端 `localhost:8000`

---

## 截图

| 页面 | 预览 |
|------|------|
| **前台首页** — 分类网格展示 | ![电脑前端页面](docs/screenshots/电脑前端页面.png) |
| **相册浏览** — 查看分类内的照片和视频 | ![手机端页面](docs/screenshots/手机前段页面.jpg) |
| **后台管理** — 仪表盘与分类管理 | ![管理页面](docs/screenshots/管理页面.png) |
| **管理员登录** | ![登录页面](docs/screenshots/登录页面.png) |

---

## 贡献

欢迎提交 Issue 和 Pull Request！

在提交 PR 前，请确保：

1. 代码风格与现有代码保持一致
2. 后端修改后运行 `python3 main.py` 确认服务正常启动
3. 前端修改后运行 `npm run build` 确认构建无报错

---

## 许可证

[MIT](LICENSE) © 2026 MomentVault
