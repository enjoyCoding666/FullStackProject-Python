# FullStackProject-Python

全栈项目的后端服务。基于 FastAPI + SQLAlchemy 2.1（异步），目前包含「产品」模块的增删改查接口。

已在 Python 3.14.7、MySQL 8.0.28 上验证。

## 技术栈

| 类别 | 选型 |
| --- | --- |
| 语言 / 包管理 | Python 3.11+、uv |
| Web 框架 | FastAPI + Pydantic v2（参数校验、接口文档） |
| ORM | SQLAlchemy 2.1（异步）+ aiomysql |
| 数据库 | MySQL 8.0+ |
| 测试 | pytest + pytest-asyncio + httpx（默认使用内存 SQLite，不依赖 MySQL） |
| 代码质量 | ruff（格式化 + 静态检查）、mypy（严格模式） |

## 目录结构

```text
.
├── app/                       # 业务代码
│   ├── main.py                # 应用入口：创建 FastAPI 实例，注册中间件、路由、异常处理器
│   ├── api/                   # 接口层：解析请求、调用 service、返回响应
│   │   ├── deps.py            #   公共依赖（数据库会话、service 实例）
│   │   └── v1/
│   │       ├── router.py      #   v1 路由汇总
│   │       └── endpoints/     #   各模块的路由函数
│   ├── core/                  # 框架级公共能力：配置、日志、异常
│   ├── crud/                  # 数据访问层：只和数据库打交道，不含业务规则
│   ├── db/                    # 数据库连接、ORM 基类、通用列类型
│   ├── models/                # SQLAlchemy ORM 模型，与 sql/ 下的建表脚本一一对应
│   ├── schemas/               # Pydantic 模型：请求参数、响应结构
│   └── services/              # 业务逻辑层：业务规则、事务范围内的操作编排
├── sql/                       # 数据库脚本，按文件名序号依次执行
├── tests/                     # 测试代码，目录结构与 app/api 保持一致
├── .env.example               # 环境变量模板
├── pyproject.toml             # 依赖与工具配置
└── uv.lock                    # 依赖锁定文件，需要提交
```

## 快速开始

### 1. 环境要求

- [uv](https://docs.astral.sh/uv/)（会按 `.python-version` 自动安装对应版本的 Python）
- MySQL 8.0 及以上。本机没有安装的话，用 Docker 起一个也可以：

  ```bash
  docker run -d --name mysql -e MYSQL_ROOT_PASSWORD=123456 -p 3306:3306 mysql:8.0
  ```

### 2. 初始化数据库

在项目根目录执行，三个脚本按序号依次执行：

```bash
mysql -u root -p < sql/001_create_database.sql
mysql -u root -p dev < sql/002_create_product.sql
mysql -u root -p dev < sql/003_init_product_data.sql   # 初始数据，可选
```

脚本文件是 UTF-8 编码，并且开头都带有 `SET NAMES utf8mb4`，所以在任何客户端默认字符集下执行都不会出现中文乱码。

### 3. 安装依赖

```bash
uv sync
```

### 4. 修改配置

```bash
cp .env.example .env            # PowerShell 用 Copy-Item .env.example .env
```

把 `.env` 里的 `DATABASE_URL` 改成你本机的数据库地址和账号密码。所有可配置项都列在 [`.env.example`](.env.example) 中，带注释。

### 5. 启动服务

```bash
uv run uvicorn app.main:app --reload
```

启动后打开 <http://127.0.0.1:8000/docs> 可以看到自动生成的接口文档，并能直接调试。

Windows 下如果发现改了代码接口没有更新，说明 uvicorn 自带的 `--reload` 在当前环境失效了：它在 Windows 上靠给子进程发 Ctrl+C 来重启，部分环境下子进程收不到这个信号，重载会一直卡住。这时改用 `watchfiles` 负责重载，效果相同：

```bash
uv run watchfiles --filter python --sigint-timeout 2 ".venv\Scripts\python.exe -m uvicorn app.main:app --port 8000" app
```

两种方式都只监听 `.py` 文件，修改 `.env` 后需要手动重启服务。

## 接口列表

所有业务接口都以 `/api/v1` 为前缀。

| 方法 | 路径 | 说明 | 成功状态码 |
| --- | --- | --- | --- |
| GET | /api/v1/health | 健康检查，会顺带检查数据库连通性 | 200 |
| GET | /api/v1/products | 分页查询产品列表 | 200 |
| GET | /api/v1/products/{product_id} | 查询产品详情 | 200 |
| POST | /api/v1/products | 新增产品 | 201 |
| PUT | /api/v1/products/{product_id} | 更新产品 | 200 |
| DELETE | /api/v1/products/{product_id} | 删除产品 | 204 |

### 查询参数（列表接口）

| 参数 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| page | 否 | 1 | 页码，从 1 开始 |
| size | 否 | 10 | 每页条数，1~100 |
| status | 否 | - | 按状态筛选：1-启用，0-禁用 |
| keyword | 否 | - | 按产品名称模糊搜索 |
| remark | 否 | - | 按备注关键词模糊搜索 |

### 请求体

新增和更新使用相同的字段，`status` 用数字表示（1-启用，0-禁用）：

```json
{
  "name": "机械键盘",
  "remark": "茶轴，手感舒适，适合长时间输入",
  "status": 1
}
```

更新接口（PUT）中三个字段都是可选的，**没有传的字段保持不变**，例如只传 `{"status": 0}` 就是禁用该产品。

### 响应示例

```json
{
  "id": 2,
  "name": "机械键盘",
  "remark": "茶轴，手感舒适，适合长时间输入",
  "status": 1,
  "create_time": "2026-12-20T10:30:00",
  "update_time": "2026-12-20T10:30:00"
}
```

列表接口返回统一的分页结构：

```json
{
  "items": [],
  "total": 0,
  "page": 1,
  "size": 10
}
```

### 错误响应

所有错误都使用 HTTP 状态码 + 统一结构，`code` 与 HTTP 状态码一致：

| 状态码 | 出现场景 |
| --- | --- |
| 404 | 查询、更新、删除的产品不存在 |
| 409 | 新增或更新时产品名称已被占用 |
| 422 | 参数校验不通过（此时 `data` 里是出错的字段列表） |
| 500 | 未预期的服务器错误 |

```json
{
  "code": 404,
  "message": "产品不存在：id=99",
  "data": null
}
```

## 开发规范

### 分层职责

调用方向固定为：`api → services → crud → models → 数据库`，只能调用下一层，不能跨层或反向依赖。

| 层 | 职责 | 不允许做的事 |
| --- | --- | --- |
| api | 声明路由、参数校验、调用 service、把 ORM 对象转成响应 schema | 写业务逻辑、直接操作数据库 |
| services | 业务规则（如名称不能重复）、把数据库异常翻译成业务异常 | 解析 HTTP 请求 |
| crud | 单表的增删改查 | 包含业务判断、提交事务 |
| models / schemas | 分别描述数据库表结构和接口数据结构 | 互相耦合 |

事务由 `app/db/session.py` 中的 `get_db_session` 统一管理：请求正常结束就提交，抛异常就回滚。因此 crud、service 层只 `flush`，不 `commit`。

### 新增一个业务模块的步骤

以新增「订单 order」模块为例，按依赖顺序从下往上写：

1. `sql/` 下新增建表脚本，序号接在最后一个之后，开头带上 `SET NAMES utf8mb4`；
2. `app/models/order.py` 定义 ORM 模型，继承 `Base`（需要时间字段的再混入 `TimestampMixin`），并在 `app/models/__init__.py` 中导出；
3. `app/schemas/order.py` 定义 `OrderCreate`、`OrderUpdate`、`OrderPublic` 等请求 / 响应结构；
4. `app/crud/order.py` 继承 `CRUDBase`，补充该表特有的查询；
5. `app/services/order.py` 编写业务逻辑，抛出 `app/core/exceptions.py` 中的业务异常；
6. `app/api/v1/endpoints/order.py` 定义路由，并在 `app/api/v1/router.py` 中注册；
7. `tests/api/v1/test_order.py` 编写接口测试。

### 其它约定

- 表名、字段名用小写字母加下划线；索引命名前缀为 `pk_`、`uk_`、`idx_`。
- ORM 模型与 `sql/` 下的建表脚本必须保持一致，改动表结构时两边同步修改，并新增一个 SQL 脚本而不是修改已执行过的脚本。
- 主键和小范围状态字段使用 `app/db/types.py` 里定义的 `PkBigInt`、`TinyIntUnsigned`，它们在 MySQL 上是对应的无符号类型，在 SQLite（测试用）上也能正常建表。
- 请求 schema 和响应 schema 相互独立，不互相继承。
- HTTP 状态码统一使用标准库 `http.HTTPStatus`。
- 配置一律通过环境变量 / `.env` 注入，代码中不出现密码等敏感信息；`.env` 已加入 `.gitignore`。

## 质量检查

提交代码前确保以下命令全部通过：

```bash
uv run ruff check .            # 静态检查
uv run ruff format --check .   # 格式检查（去掉 --check 即自动格式化）
uv run mypy                    # 类型检查
uv run pytest                  # 接口测试（内存 SQLite，无需 MySQL）
```

需要对真实 MySQL 跑同一套测试时，先建一个**专用的空库**，再通过环境变量指定连接：

```bash
TEST_DATABASE_URL="mysql+aiomysql://root:密码@主机:3306/测试库名?charset=utf8mb4" uv run pytest
```

测试过程中会反复建表、删表，不要把它指向存有数据的库。

## 小提示

- Windows 下用 curl 调试带中文的请求时，终端需要先切换到 UTF-8（`chcp 65001`），否则中文会按 GBK 发出去；直接用 `/docs` 页面调试则没有这个问题。
