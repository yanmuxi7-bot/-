# 游戏买量素材 AI 拆解平台 MVP

## 项目简介

这是一个面向游戏投放团队、买量设计师、素材制作团队和创意策划的 Web MVP。系统支持项目化管理买量素材，上传或录入图片后进行 OCR、AI 拆解、Prompt 生成、标签推荐、搜索筛选、导出和批量处理。

当前版本优先保证本地可运行、数据链路完整、后续可替换真实 AI/OCR Provider。

## 当前已完成功能

- 项目管理：创建项目、项目列表、项目详情、项目级默认自动处理配置。
- 图片管理：按 URL 添加图片、本地图片上传、本地静态预览、图片详情页。
- OCR MVP：DummyOCRProvider，占位式文案提取链路。
- AI 拆解 MVP：DummyAnalysisProvider，可切换 OpenAIAnalysisProvider。
- Prompt MVP：生成 text-to-image prompt、video prompt、creative brief。
- 标签系统：手动添加、移除、Dummy 推荐标签。
- 搜索筛选：按项目、文件名、OCR/分析/Prompt 文本、标签、状态、收藏筛选。
- 单图工作台：展示图片、OCR、AI 拆解、Prompt、标签，并支持手动触发处理。
- 导出：单图 Markdown 和 JSON 导出。
- 状态管理：review_status 和 favorite。
- 项目概览：素材数量、状态分布、处理覆盖率、Top 标签。
- 批量处理：按项目筛选批量处理、勾选素材局部批量处理。

## 当前未实现功能

- 真实 OCR。
- 真实图片生成。
- SAM 分割、局部重绘、PSD 分层导出。
- 队列、异步任务、任务历史和进度条。
- 用户系统、权限系统、团队协作。
- S3/OSS 云存储。
- 部署配置。

## 技术栈

- Frontend: Next.js 15, TypeScript, TailwindCSS, shadcn/ui 风格组件, lucide-react。
- Backend: FastAPI, Python 3.12, SQLAlchemy, Alembic。
- Database: PostgreSQL。
- Storage: 本地文件存储。
- AI: Dummy Provider 默认启用，可配置 OpenAI Responses API 多模态分析 Provider。

## 环境变量

后端：

```powershell
cd backend
copy .env.example .env
```

核心变量：

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/game_ads_ai
PUBLIC_BASE_URL=http://127.0.0.1:8000
LOCAL_STORAGE_PATH=./storage
ANALYSIS_PROVIDER=dummy
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

前端：

```powershell
cd frontend
copy .env.example .env.local
```

核心变量：

```env
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
API_BASE_URL=http://127.0.0.1:8000
```

不要提交 `.env` 或 `.env.local`。

## 数据库准备

创建 PostgreSQL 数据库：

```powershell
createdb -U postgres game_ads_ai
```

如果 `createdb` 不在 PATH：

```powershell
psql -U postgres -c "CREATE DATABASE game_ads_ai;"
```

执行迁移：

```powershell
cd backend
py -m alembic upgrade head
```

查看当前迁移：

```powershell
py -m alembic current
```

## 后端启动

```powershell
cd backend
py -m pip install -e ".[dev]"
py -m alembic upgrade head
py -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

健康检查：

```text
http://127.0.0.1:8000/health
```

预期返回：

```json
{
  "status": "ok",
  "service": "game-ads-ai-backend"
}
```

## 前端启动

```powershell
cd frontend
npm install
npm run dev
```

访问：

```text
http://localhost:3000
```

类型检查：

```powershell
npm run typecheck
```

## OpenAI Provider 使用说明

默认使用 Dummy Provider：

```env
ANALYSIS_PROVIDER=dummy
```

该模式不需要 OpenAI Key，适合本地开发和无额度环境。

切换 OpenAI 多模态分析：

```env
ANALYSIS_PROVIDER=openai
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
OPENAI_IMAGE_DETAIL=auto
OPENAI_TIMEOUT_SECONDS=60
```

本地上传图片会读取本地文件并转为 Base64 data URL；外部 URL 图片会优先以 image URL 传入模型。未配置 Key 或调用失败时，分析结果会记录失败状态和错误信息，不影响项目其它功能。

## 本地验收流程

1. 启动 PostgreSQL，并确认 `game_ads_ai` 数据库存在。
2. 在 `backend` 执行 `py -m alembic upgrade head`。
3. 启动后端，打开 `/health`。
4. 启动前端，打开 `http://localhost:3000`。
5. 创建项目。
6. 上传本地图片或按 URL 添加图片。
7. 在项目详情页查看图片列表和项目概览。
8. 在单图工作台触发 OCR、AI 拆解、Prompt、标签推荐。
9. 测试搜索筛选、状态收藏、导出 Markdown/JSON。
10. 测试项目级批量处理和勾选素材局部批量处理。

## Git 提交注意

根目录 `.gitignore` 已忽略本地环境、依赖、构建产物、上传图片、日志、临时目录和本地数据库文件。提交前建议执行：

```powershell
git status --short
```

确认不会提交：

- `.env`
- `.env.local`
- `node_modules`
- `.venv`
- `.next`
- `__pycache__`
- `backend/storage/images`
- 本地日志、临时文件、本地数据库文件
