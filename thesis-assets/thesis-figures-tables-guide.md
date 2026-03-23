# 论文补图补表建议

以下内容根据当前论文《学位论文格式规范性自动检测系统设计与实现》的章节结构生成，适合直接插入第4章和第5章。

## 建议插图位置

1. `4.1 系统总体架构设计` 后插入
   图题：`图4-1 系统总体架构图`
   文件：`fig-4-1-system-architecture.svg`

2. `4.3 核心流程设计（检测主流程、重跑流程、复核流程）` 中“检测主流程”说明后插入
   图题：`图4-2 论文检测主流程图`
   文件：`fig-4-2-detection-main-flow.svg`

3. `5.5 DeepSeek 标点复核实现` 中插入
   图题：`图5-1 标点问题 AI 复核流程图`
   文件：`fig-5-1-ai-review-flow.svg`

## 建议插表位置

1. `4.2 功能模块设计` 后插入
   表题：`表4-1 系统功能模块说明`

| 模块名称 | 主要职责 | 输入 | 输出 |
|---|---|---|---|
| 论文提交模块 | 接收用户上传论文文件或文件路径，完成基础校验 | 本地文件、论文路径 | 可检测论文文件 |
| 检测任务模块 | 创建任务、异步执行检测、维护状态流转、支持任务重跑 | 文件路径、任务编号 | 任务状态、执行记录 |
| 结果解析模块 | 解析 C# 检测引擎输出的原始文本 | 标准输出文本 | 结构化 JSON 结果 |
| 结果展示模块 | 按模块展示问题数量和问题详情 | 结构化结果 | 前端可视化页面 |
| 智能复核模块 | 对高歧义标点问题进行二次语义判断 | 候选问题列表 | keep/drop 决策与复核说明 |

2. `4.4 数据库设计` 后插入
   表题：`表4-2 detection_tasks 任务表结构`

| 字段名 | 类型 | 说明 |
|---|---|---|
| id | String(36) | 任务唯一标识 |
| file_path | String(1024) | 论文文件路径 |
| master_type | Integer | 论文类型标识，当前本科模式固定为 1 |
| status | String(32) | 任务状态，如 queued、running、succeeded、failed |
| created_at | DateTime | 任务创建时间 |
| started_at | DateTime | 任务开始执行时间 |
| finished_at | DateTime | 任务完成时间 |
| duration_ms | Integer | 检测耗时，单位为毫秒 |
| exit_code | Integer | 检测程序退出码 |
| std_out | LONGTEXT | 原始检测输出 |
| std_err | LONGTEXT | 原始错误输出 |
| structured | JSON / Text | 结构化结果 |
| error_message | LONGTEXT | 后端异常信息 |

3. `4.5 接口设计` 后插入
   表题：`表4-3 核心接口设计表`

| 接口路径 | 请求方法 | 主要功能 |
|---|---|---|
| `/api/upload` | POST | 上传论文文件并返回保存路径 |
| `/api/tasks` | POST | 创建检测任务，可选择自动启动 |
| `/api/tasks` | GET | 获取最近检测任务列表 |
| `/api/tasks/{task_id}` | GET | 查询指定任务详情与结构化结果 |
| `/api/tasks/{task_id}/run` | POST | 对指定任务重新发起检测 |
| `/api/detect` | POST | 直接执行一次检测并返回结果 |
| `/health` | GET | 检查后端服务状态 |
| `/health/db` | GET | 检查数据库连接状态 |
| `/health/detector` | GET | 检查检测引擎服务状态 |
| `/health/ai` | GET | 检查 AI 复核模块配置状态 |

## 插入说明

1. 图题建议采用：`图4-1 系统总体架构图` 这种格式，置于图下方居中。
2. 表题建议采用：`表4-1 系统功能模块说明` 这种格式，置于表上方居中。
3. 如果 Word 插入 SVG 后样式异常，可先在浏览器打开 SVG 再另存为 PNG 使用。
