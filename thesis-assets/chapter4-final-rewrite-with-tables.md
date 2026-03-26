# 第4章 系统设计（终稿版，含表4-1至表4-6）

以下内容根据当前项目真实代码、数据库结构与接口实现整理，适合作为第4章正文使用，并与表4-1至表4-6对应。

---

## 4.1 系统架构设计

本系统采用前后端分离的 B/S（Browser/Server）架构设计，并结合多层服务调用方式组织整体业务流程。前端使用 Vue 3 与 TypeScript 构建用户界面，实现论文文件上传、任务历史查看、检测结果可视化展示等功能；后端业务层基于 Python Flask 实现，主要负责文件处理、任务创建、状态管理、结果结构化解析以及 AI 辅助复核；在最核心的论文格式检测层，系统采用基于 C# 与 .NET 8.0 的 detector-api 服务，通过 `DocumentFormat.OpenXml` 完成对 `.docx` 文档的结构化读取和规则校验。

在系统运行过程中，前端首先通过 HTTP 请求调用 Python 后端接口，后端在保存文件并创建检测任务后，再通过内部 HTTP 接口调用 detector-api。detector-api 进一步调用本科论文检测程序，对摘要、正文、页眉页脚、图表、参考文献、附录和标点等部分进行规则检测，并将原始输出返回给 Python 后端。随后，后端对结果进行结构化整理，并在需要时触发大模型辅助复核逻辑，最终将处理后的检测结果返回前端展示。

数据层采用 MySQL 关系型数据库进行持久化存储，并结合 SQLAlchemy 完成数据映射与访问。整体架构遵循“表现层—业务层—核心检测层—数据持久层”的分层思想，有利于降低各模块之间的耦合度，并提升系统的可维护性与扩展能力。系统总体架构如图4-1所示。

建议插图：`图4-1 系统总体架构图`  
对应文件：[fig-4-1-system-architecture-v2.svg](E:\Graduation\thesis-assets\fig-4-1-system-architecture-v2.svg)

---

## 4.2 系统功能模块设计

根据本科毕业论文格式检测的实际业务需求，系统在功能上主要划分为前端交互模块、论文检测任务调度模块以及格式检测与 AI 复核模块。

前端交互模块主要负责提供学生端与教师端两类界面。学生端支持论文上传、检测任务创建、任务重跑和结果查看；教师端支持浏览全部检测任务，并按照状态或关键词进行筛选，从而便于整体查看检测情况。需要说明的是，当前系统的角色区分主要用于前端页面展示，并未在后端实现完整的 JWT 鉴权与权限控制体系。

论文检测任务调度模块是系统流程衔接的关键部分。当用户上传文件后，Flask 后端会保存论文文件，并在数据库中创建检测任务记录，然后通过后台线程异步启动检测流程。该模块既避免了前端请求阻塞，也使任务状态能够在排队、运行、成功和失败之间清晰流转。

格式检测与 AI 复核模块则是系统的核心。C# 检测引擎负责执行规则检测，Python 后端负责对原始输出进行结构化解析，并在必要时调用 DeepSeek 大模型对标点误报进行辅助复核。通过这种“规则检测 + AI 复核”的双层处理方式，系统能够在保证检测效率的同时提高复杂场景下的结果合理性。

建议插图：`图4-2 系统功能模块划分图`  
对应文件：[fig-4-2-functional-modules.svg](E:\Graduation\thesis-assets\fig-4-2-functional-modules.svg)

---

## 4.3 数据库设计

数据库是本系统的数据存储核心。结合当前项目实现，系统并未单独设计用户表和检测报告表，而是以检测任务为核心对象，将任务信息、检测输出和结构化结果统一存储在 `detection_tasks` 表中。这种设计虽然简化了表结构，但已经能够满足当前系统对任务管理、结果展示和历史查询的主要需求。

从逻辑上看，数据库主要需要完成三类信息的保存：第一类是任务基础信息，包括任务编号、文件路径、论文类型与状态等；第二类是检测执行信息，包括开始时间、结束时间、执行耗时和程序退出码等；第三类是检测结果信息，包括原始标准输出、标准错误、结构化结果以及异常信息等。基于这一思路，系统核心数据结构设计如下表所示。

### 表4-1 检测任务表（detection_tasks）

此表用于记录每一次论文检测任务的生命周期信息，是当前系统唯一的核心数据库表。

| 字段名（Field） | 数据类型（Type） | 长度（Length） | 约束（Constraints） | 说明（Description） |
|---|---|---|---|---|
| id | VARCHAR | 36 | 主键，非空 | 检测任务唯一标识，采用 UUID |
| file_path | VARCHAR | 1024 | 非空 | 论文文件的绝对路径 |
| master_type | INT | 11 | 非空，默认值 1 | 论文类型标识，当前本科模式固定为 1 |
| status | VARCHAR | 32 | 非空，默认值 `queued` | 任务状态，如 `queued`、`running`、`succeeded`、`failed` |
| created_at | DATETIME | - | 非空 | 任务创建时间 |
| started_at | DATETIME | - | 可空 | 任务开始执行时间 |
| finished_at | DATETIME | - | 可空 | 任务完成时间 |
| duration_ms | INT | 11 | 可空 | 检测耗时，单位为毫秒 |
| exit_code | INT | 11 | 可空 | 底层检测程序退出码 |
| std_err | LONGTEXT | - | 可空 | 原始标准错误输出 |
| std_out | LONGTEXT | - | 可空 | 原始标准输出 |
| structured | JSON / TEXT | - | 可空 | 结构化检测结果 |
| error_message | LONGTEXT | - | 可空 | 后端异常信息 |

### 表4-2 结构化检测结果字段表（structured）

该表并非独立数据库表，而是 `detection_tasks.structured` 字段中的主要逻辑结构，用于存储 Python 后端解析后的检测结果。

| 字段名（Field） | 数据类型（Type） | 长度（Length） | 约束（Constraints） | 说明（Description） |
|---|---|---|---|---|
| summary | JSON Object | - | 可空 | 保存检测汇总信息 |
| sections | JSON Array | - | 可空 | 保存各检测模块的问题详情 |
| meta | JSON Object | - | 可空 | 保存页码提取和过程提示信息 |
| summary.section_count | INT | 11 | 可空 | 检测模块总数 |
| summary.failed_section_count | INT | 11 | 可空 | 失败模块数量 |
| summary.issue_count | INT | 11 | 可空 | 问题总数 |
| summary.has_issues | BOOLEAN | 1 | 可空 | 是否存在问题 |

### 表4-3 AI 复核结果字段表（ai_assist.punctuation_review）

该表同样属于逻辑字段结构，用于保存 AI 标点复核结果。

| 字段名（Field） | 数据类型（Type） | 长度（Length） | 约束（Constraints） | 说明（Description） |
|---|---|---|---|---|
| model | VARCHAR | 100 | 可空 | 调用的大模型名称 |
| apply_result | BOOLEAN | 1 | 可空 | 是否将 AI 结果直接应用到最终输出 |
| enabled | BOOLEAN | 1 | 可空 | 是否启用 AI 复核 |
| called | BOOLEAN | 1 | 可空 | 本次检测是否实际调用了 AI |
| reviewed_issue_count | INT | 11 | 可空 | 参与 AI 复核的问题数量 |
| reason | VARCHAR | 255 | 可空 | 未调用或失败时的原因说明 |
| result | JSON / TEXT | - | 可空 | AI 返回的决策结果 |

---

## 4.4 接口规范与设计

在前后端分离以及 Python 与 C# 混合调用的系统架构下，各模块之间的交互依赖统一、清晰的接口规范。当前系统接口主要可以分为两类：第一类是前端与 Flask 后端之间的业务接口；第二类是 Flask 后端与 detector-api 之间的内部调用接口。

在设计原则上，系统接口尽量遵循资源语义清晰、请求方式简单、返回结构统一的要求。当前后端返回结果主要采用 JSON 格式，并通过 `success` 字段配合具体业务对象进行封装。与某些完整业务系统不同，当前项目尚未实现基于 JWT 的严格鉴权机制，因此接口安全更多依赖本地部署环境和开发场景控制。

根据项目当前的核心流程，最关键的接口包括文件上传接口、任务详情查询接口以及 Python 调用 C# 的内部检测接口。

### 表4-4 上传论文文件接口

此接口用于前端向 Flask 后端上传 `.doc` 或 `.docx` 格式的论文文件，并返回服务器端保存路径。

| 接口属性 | 详细说明 |
|---|---|
| 接口路径 | `/api/upload` |
| 请求方式 | `POST` |
| 请求类型 | `multipart/form-data` |
| 鉴权要求 | 当前版本无 JWT 鉴权要求 |
| 请求参数 | `file`：上传的论文 Word 文档（必填） |
| 响应格式 | `JSON` |
| 成功响应示例 | `{ "success": true, "file_path": "E:\\Graduation\\Papers\\test.docx" }` |
| 异常响应示例 | `{ "success": false, "error": "file is required" }` |

### 表4-5 获取检测任务详情接口

该接口用于前端轮询查询指定任务的执行状态，并在任务完成后获取完整检测结果。

| 接口属性 | 详细说明 |
|---|---|
| 接口路径 | `/api/tasks/{task_id}` |
| 请求方式 | `GET` |
| 请求类型 | 无附加 Body，参数通过路径传递 |
| 鉴权要求 | 当前版本无 JWT 鉴权要求 |
| 请求参数 | `task_id`：检测任务 UUID |
| 响应格式 | `JSON` |
| 成功响应示例 | `{ "success": true, "task": { "id": "...", "status": "succeeded", "structured": { ... } } }` |
| 异常响应示例 | `{ "success": false, "error": "task not found" }` |

### 表4-6 内部核心文档检测接口（Python -> detector-api）

该接口对终端用户不可见，仅供 Python 后端在后台调用 detector-api 执行底层检测。

| 接口属性 | 详细说明 |
|---|---|
| 接口路径 | `http://127.0.0.1:5205/detect`（默认，可通过环境变量配置） |
| 请求方式 | `POST` |
| 请求类型 | `application/json` |
| 鉴权要求 | 内部服务调用，当前版本无单独鉴权实现 |
| 请求参数 | `{ "filePath": "E:\\Graduation\\Papers\\test.docx", "masterType": 1 }` |
| 响应格式 | `JSON` |
| 成功响应示例 | `{ "success": true, "exitCode": 0, "stdOut": "...", "stdErr": "", "durationMs": 46311 }` |
| 异常响应示例 | `{ "success": false, "error_message": "Detection request failed" }` |

---

## 插图与表格对应关系

1. `4.1 系统架构设计`：插入 `图4-1 系统总体架构图`
2. `4.2 系统功能模块设计`：插入 `图4-2 系统功能模块划分图`
3. `4.3 数据库设计`：插入 `表4-1`、`表4-2`、`表4-3`
4. `4.4 接口规范与设计`：插入 `表4-4`、`表4-5`、`表4-6`

