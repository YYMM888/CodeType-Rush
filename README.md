# CodeType Rush - 编程打字测速闯关小游戏

## 项目概述

CodeType Rush 是一款编程打字测速闯关小游戏，玩家通过输入代码片段来提升打字速度和准确率。系统包含5个难度等级，从入门到大师逐级挑战。

## 技术栈

- **后端**: Python 3.11+ / FastAPI / Uvicorn
- **前端**: Vue 3 / Vite / Pinia / Vue Router / Axios
- **数据存储**: 本地 JSON 文件（无数据库依赖）

## 项目结构

```
CodeType Rush/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 入口
│   │   ├── config.py            # 配置管理
│   │   ├── logger.py            # 日志缓存
│   │   ├── models/
│   │   │   └── schemas.py       # Pydantic 数据模型
│   │   ├── routers/
│   │   │   ├── questions.py     # 题库路由
│   │   │   ├── game.py          # 游戏路由
│   │   │   ├── records.py       # 成绩路由
│   │   │   └── system.py        # 系统配置/日志路由
│   │   └── services/
│   │       ├── file_service.py  # JSON 安全读写
│   │       ├── question_service.py  # 题库业务
│   │       ├── game_service.py      # 测速计分业务
│   │       └── record_service.py    # 成绩记录业务
│   ├── data/                    # JSON 数据文件
│   ├── logs/                    # 运行日志
│   ├── tests/                   # 测试用例
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── views/               # 页面组件
│   │   ├── components/          # 通用组件
│   │   ├── stores/              # Pinia 状态管理
│   │   ├── api/                 # API 封装
│   │   └── router/              # 路由配置
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## 快速启动

### 后端

```bash
cd backend

# 创建虚拟环境
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 启动服务 (默认端口 8000)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端启动后访问 http://localhost:8000/docs 查看 API 文档。

### 前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器 (默认端口 3000)
npm run dev
```

前端启动后访问 http://localhost:3000 进入游戏。

### 运行测试

```bash
cd backend
pytest tests/ -v
```

## API 接口

| 方法   | 路径                          | 说明           |
|--------|-------------------------------|----------------|
| GET    | /api/questions                | 获取题目列表   |
| POST   | /api/questions                | 添加题目       |
| PUT    | /api/questions/{id}           | 更新题目       |
| DELETE | /api/questions/{id}           | 删除题目       |
| GET    | /api/questions/count          | 题目数量统计   |
| POST   | /api/game/start               | 开始游戏       |
| POST   | /api/game/submit              | 提交答案       |
| POST   | /api/game/finish              | 结束游戏       |
| GET    | /api/game/session/{id}        | 获取会话状态   |
| GET    | /api/records                  | 获取成绩记录   |
| GET    | /api/records/leaderboard      | 排行榜         |
| DELETE | /api/records                  | 清空记录       |
| GET    | /api/system/config            | 获取配置       |
| PUT    | /api/system/config            | 更新配置       |
| GET    | /api/system/logs              | 获取运行日志   |
| GET    | /api/system/health            | 健康检查       |

## 配置说明

配置文件位于 `backend/data/config.json`，首次启动自动生成。

```json
{
  "max_questions_per_level": 5,
  "levels": [
    {"id": 1, "name": "入门", "time_limit": 60, "min_accuracy": 0.6, "min_speed": 10},
    {"id": 2, "name": "初级", "time_limit": 50, "min_accuracy": 0.7, "min_speed": 20},
    {"id": 3, "name": "中级", "time_limit": 45, "min_accuracy": 0.8, "min_speed": 30},
    {"id": 4, "name": "高级", "time_limit": 40, "min_accuracy": 0.85, "min_speed": 40},
    {"id": 5, "name": "大师", "time_limit": 30, "min_accuracy": 0.9, "min_speed": 50}
  ],
  "scoring": {
    "base_score_per_char": 10,
    "speed_bonus_multiplier": 1.5,
    "accuracy_bonus_multiplier": 2.0,
    "combo_bonus": 50
  }
}
```

| 配置项 | 说明 |
|--------|------|
| max_questions_per_level | 每关最多抽取题目数 |
| levels[].time_limit | 每题限时（秒） |
| levels[].min_accuracy | 通关最低正确率 |
| levels[].min_speed | 通关最低速度（字符/分钟） |
| scoring.base_score_per_char | 每正确字符基础分 |

## 边界情况处理

1. **空题库**: 开始游戏时若对应关卡无题目，返回 400 错误提示
2. **非法输入**: Pydantic 模型校验，自动返回 422 错误
3. **并发读写**: 文件锁 (RLock) + 原子写入 (先写临时文件再 replace)
4. **文件损坏**: 自动从 .bak 备份恢复；解析失败返回默认值

## 测试覆盖

- `test_question_service.py` — 题库 CRUD、空内容、无效等级
- `test_game_service.py` — 游戏流程、空题库、评分逻辑、空输入
- `test_record_service.py` — 成绩记录、排行榜、按玩家/关卡筛选
- `test_api.py` — 全部 HTTP 接口端到端测试
- `test_concurrent.py` — 并发写入、损坏文件恢复、空文件处理

## 五大模块划分

| 模块 | 职责 | 核心文件 |
|------|------|----------|
| 题库管理 | 题目 CRUD、按关卡/语言分类 | question_service.py |
| 测速计分 | 输入对错判定、计时、评分 | game_service.py |
| API 服务 | 路由分发（不含业务逻辑） | routers/*.py |
| 前端交互 | 打字界面、计时器、成绩展示 | views/*.vue, components/*.vue |
| 配置日志 | 运行配置、日志缓存 | config.py, logger.py |
