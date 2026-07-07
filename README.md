# FastAPI Todo API

一个用于学习 FastAPI 的 Todo API 示例，已经从单文件内存版升级为更接近真实项目的结构。

## 启动

```powershell
.\.venv\Scripts\activate
alembic upgrade head
uvicorn app.main:app --reload --host 127.0.0.1 --port 8010
```

接口文档：

```text
http://127.0.0.1:8010/docs
```

## 认证流程

1. 调用 `POST /auth/register` 注册用户。
2. 调用 `POST /auth/token` 登录，使用表单字段 `username` 和 `password`。
3. 在 `/docs` 右上角点 `Authorize`，填入返回的 JWT。
4. 之后访问 `/todos` 时，FastAPI 会通过 token 找到当前用户。

## 数据库迁移

首次启动或拉到新迁移后，执行：

```powershell
alembic upgrade head
```

修改 `app/models.py` 后，生成迁移：

```powershell
alembic revision --autogenerate -m "describe schema change"
```

生成后先检查 `alembic/versions/` 下的新脚本，再执行：

```powershell
alembic upgrade head
```

常用检查和回滚：

```powershell
alembic current
alembic history
alembic downgrade -1
```

## 测试

```powershell
python -m pytest -q
```

## 已实现接口

```text
GET    /
POST   /auth/register
POST   /auth/token
GET    /auth/me
GET    /todos?completed=true&offset=0&limit=20
GET    /todos/{todo_id}
POST   /todos
PATCH  /todos/{todo_id}
DELETE /todos/{todo_id}
```

## 进阶点

- `APIRouter`：按业务模块拆分路由
- `Depends`：注入数据库会话
- SQLModel：用 SQLite 持久化 Todo
- Pydantic schema：区分创建、修改、响应模型
- 查询参数校验：分页、过滤、范围限制
- `HTTPException`：返回标准错误状态码
- `pytest` + `TestClient`：接口测试
- 依赖覆盖：测试时把真实数据库替换成内存数据库
- OAuth2 + JWT：登录后通过 Bearer Token 访问受保护接口
- Alembic：数据库结构变更版本化
