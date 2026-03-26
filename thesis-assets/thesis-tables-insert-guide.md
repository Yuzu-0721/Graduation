# 论文表格插入建议

以下表格根据当前项目实际实现整理，可直接插入论文第4章和第5章。

## 一、建议插入位置

1. `4.2 功能模块设计` 后插入 `表4-1 系统功能模块划分`
2. `4.4 数据库设计（任务表、结果字段、JSON 结构）` 中插入 `表4-2 detection_tasks任务表结构`
3. `4.4 数据库设计（任务表、结果字段、JSON 结构）` 中、介绍结构化结果后插入 `表4-3 结构化检测结果JSON设计`
4. `5.1 C# 检测引擎实现` 后插入 `表5-1 本科论文检测规则模块划分`
5. `5.2 Python后端实现` 后插入 `表5-2 核心对象与服务关系表`

---

## 表4-1 系统功能模块划分

建议插入位置：`4.2 功能模块设计` 末尾。

| 模块名称 | 主要职责 | 关键输入 | 关键输出 |
|---|---|---|---|
| 论文提交模块 | 接收用户上传的论文文件或路径，完成基础校验与保存 | 本地`.docx`文件、文件路径 | 可用于检测的论文文件 |
| 检测任务模块 | 创建检测任务、异步执行检测、更新任务状态、支持重跑 | 文件路径、任务编号 | 任务状态、执行记录 |
| 检测结果解析模块 | 解析检测程序原始文本输出，提取模块、问题与统计信息 | 标准输出文本 | 结构化JSON结果 |
| 结果展示模块 | 按检测模块展示问题数和问题详情，支持查看历史记录 | 结构化结果、任务详情 | 前端可视化页面 |
| 智能复核模块 | 对高歧义标点问题进行二次语义判断，降低误报率 | 候选标点问题列表 | 复核结论、保留或过滤结果 |

---

## 表4-2 detection_tasks任务表结构

建议插入位置：`4.4 数据库设计（任务表、结果字段、JSON结构）` 中“任务表设计”之后。

| 字段名 | 数据类型 | 是否可空 | 说明 |
|---|---|---|---|
| id | String(36) | 否 | 检测任务唯一标识，采用UUID |
| file_path | String(1024) | 否 | 论文文件绝对路径 |
| master_type | Integer | 否 | 论文类型标识，当前本科模式固定为1 |
| status | String(32) | 否 | 任务状态，如`queued`、`running`、`succeeded`、`failed` |
| created_at | DateTime | 否 | 任务创建时间 |
| started_at | DateTime | 是 | 任务开始执行时间 |
| finished_at | DateTime | 是 | 任务结束时间 |
| duration_ms | Integer | 是 | 检测耗时，单位为毫秒 |
| exit_code | Integer | 是 | 底层检测程序退出码 |
| std_out | LONGTEXT | 是 | 检测程序标准输出，保存原始检测结果 |
| std_err | LONGTEXT | 是 | 检测程序标准错误输出 |
| structured | JSON / Text | 是 | 结构化检测结果 |
| error_message | LONGTEXT | 是 | 后端异常信息 |

---

## 表4-3 结构化检测结果JSON设计

建议插入位置：`4.4 数据库设计（任务表、结果字段、JSON结构）` 中“结构化结果设计”之后，或者 `5.4 结构化解析实现` 开头。

| 顶层字段 | 子字段 | 含义 | 示例说明 |
|---|---|---|---|
| summary | section_count | 检测模块总数 | 例如16个检测模块 |
| summary | failed_section_count | 存在问题的模块数量 | 例如10个模块失败 |
| summary | issue_count | 全部问题总数 | 例如190项问题 |
| summary | has_issues | 是否存在问题 | `true`或`false` |
| sections | index | 模块序号 | 如第1个检测模块 |
| sections | name | 模块名称 | 如“摘要检测”“正文检测” |
| sections | status | 模块状态 | `passed`或`failed` |
| sections | issue_count | 当前模块问题数 | 如摘要部分2项问题 |
| sections | issues | 问题明细列表 | 保存每条错误信息 |
| meta | prelude_lines | 检测前导信息 | 如页码提取结果 |
| meta | meta_lines | 过程提示信息 | 如“报告生成成功” |
| ai_assist | punctuation_review | AI标点复核结果 | 保存模型、是否调用、复核结论等 |

---

## 表5-1 本科论文检测规则模块划分

建议插入位置：`5.1 C# 检测引擎实现` 后。

| 检测模块 | 对应实现文件 | 当前作用 |
|---|---|---|
| 摘要检测 | `Undergraduate/Abstract.cs` | 检测中文摘要、英文摘要、关键词等格式问题 |
| 结论与致谢检测 | `Undergraduate/ConclusionAndThanks.cs` | 检测结论、总结与展望、致谢部分 |
| 公式检测 | `Undergraduate/Formula.cs` | 检测公式编号与格式 |
| 参考文献检测 | `Undergraduate/Reference.cs` | 检测参考文献编号、格式与引用 |
| 图片检测 | `Undergraduate/Figure.cs` | 检测图序、图名和图题样式 |
| 表格检测 | `Undergraduate/Tabledect.cs` | 检测表序、表名和表内格式 |
| 页眉页脚检测 | `Undergraduate/HeaderFooter.cs` | 检测页眉字体、字号和内容 |
| 附录检测 | `Undergraduate/Appendix.cs` | 检测附录标题与正文格式 |
| 标点检测 | `Undergraduate/Punctuation.cs` | 检测正文中不规范的英文标点 |

注：当前版本已临时关闭封面检测和目录检测，因此未纳入本科检测主流程。

---

## 表5-2 核心对象与服务关系表

建议插入位置：`5.2 Python后端实现` 后，或 `4.1 系统总体架构设计` 中作为补充表格。

| 对象/服务 | 所在位置 | 主要职责 | 关联对象 |
|---|---|---|---|
| DetectionTask | `app/models.py` | 定义检测任务数据模型并映射数据库表 | MySQL、task_worker |
| DetectorClient | `client/detector_client.py` | 调用 detector-api 执行论文检测 | Flask后端、detector-api |
| run_detection_task | `app/task_worker.py` | 后台线程中执行任务、写回检测结果 | DetectionTask、DetectorClient |
| parse_detection_output | `app/parsers/detection_output_parser.py` | 将原始输出解析为结构化JSON | task_worker、main.py |
| DeepSeekPunctuationReviewer | `app/ai_punctuation.py` | 对标点误报问题进行AI复核 | parse_detection_output、DeepSeek API |
| detector-api | `services/detector-api` | 封装C#检测程序为HTTP服务 | Python后端、PaperFormatDetection.exe |
| PaperDetection | `Undergraduate/PaperDetection.cs` | 串联各个本科检测模块的执行流程 | Abstract、Reference、Figure等检测类 |

---

## 使用建议

1. 表题建议采用“表4-1 系统功能模块划分”这种格式，置于表格上方居中。
2. 如果你的论文表格较多，建议优先插入 `表4-2`、`表4-3` 和 `表5-1`，这三张和你的项目实现最贴合。
3. 如果需要，我还可以继续为你补两张更偏论文风格的表：
   - “系统测试环境配置表”
   - “关键功能测试用例表”

---

## 表6-1 系统测试环境配置表

建议插入位置：`6.1 测试环境与测试方法` 后。

| 环境类型 | 配置内容 | 说明 |
|---|---|---|
| 操作系统 | Windows 10/11 64位 | 论文检测程序与后端服务运行环境 |
| C#检测引擎 | .NET Framework / OpenXML | 负责本科论文格式规则检测 |
| detector-api | ASP.NET Core Web API | 封装底层检测程序为HTTP服务 |
| Python后端 | Python 3.12 + Flask | 负责任务管理、结构化解析与AI复核 |
| 前端框架 | Vue 3 + Vite | 实现论文上传、任务历史与结果展示 |
| 数据库 | MySQL 8.x | 保存任务信息与检测结果 |
| AI复核服务 | DeepSeek API | 对高歧义标点问题进行辅助复核 |
| 测试文档 | `.docx`本科毕业论文样本 | 包括规范样本与问题样本 |

---

## 表6-2 关键功能测试用例表

建议插入位置：`6.2 功能测试` 后。

| 测试编号 | 测试功能 | 输入/操作 | 预期结果 |
|---|---|---|---|
| TC-01 | 文件上传 | 上传一篇合法`.docx`论文文件 | 文件上传成功，返回保存路径 |
| TC-02 | 任务创建 | 根据上传后的文件路径创建检测任务 | 成功生成任务编号，状态为`queued` |
| TC-03 | 任务执行 | 提交检测任务并等待后台执行 | 任务状态由`queued`变为`running`，最终变为`succeeded`或`failed` |
| TC-04 | 结果查询 | 调用任务详情接口查询结果 | 返回原始输出、结构化结果和执行耗时 |
| TC-05 | 任务重跑 | 对已完成任务调用重跑接口 | 任务重新进入排队状态并再次执行 |
| TC-06 | 历史任务展示 | 访问任务列表页面 | 正确显示最近任务编号、状态和创建时间 |
| TC-07 | 结构化展示 | 查看检测结果详情页 | 按检测模块展示问题数量和问题明细 |
| TC-08 | AI标点复核 | 对含英文文献标点的样本启用AI复核 | 合理引用场景下的部分标点误报被过滤或标注 |

---

## 在 Word 里如何把这些内容做成表

你现在看到的是 Markdown 表格，它在编辑器里会显示成一堆 `|`。要变成论文里的正式表格，最简单的方法是下面这个：

### 方法一：直接复制到 Word，再“将文字转换成表格”

1. 从本文件里只复制表格正文部分。
   例如从
   `| 字段名 | 数据类型 | 是否可空 | 说明 |`
   一直复制到该表最后一行。
2. 粘贴到 Word 中。
3. 选中刚粘贴的这些文字。
4. 在 Word 顶部点击：
   `插入` -> `表格` -> `将文字转换成表格`
5. 在弹窗中选择：
   - 列数：Word 会自动识别
   - 文字分隔位置：选择“其他字符”
   - 输入：`|`
6. 点击确定后，再把最左和最右多出来的空列删掉即可。

这个方法最快，适合你现在这些表。

### 方法二：先在 Excel 里整理，再粘贴到 Word

如果你想更容易调宽度和边框，可以：

1. 先把表格内容按列整理到 Excel
2. 在 Excel 里调整列宽、换行和对齐
3. 复制整个表格到 Word
4. 在 Word 中再加表题，例如“表4-2 detection_tasks任务表结构”

这种方法适合字段较多、文字较长的表，比如 `表4-2` 和 `表6-2`。

### 方法三：我帮你再生成一份“制表符分列版”

如果你觉得 `|` 转表格还是麻烦，我也可以下一步直接给你生成一份：

- 每列用 Tab 分隔
- 复制进 Word 后直接“将文字转换成表格”
- 不用再处理左右空列

这个版本会更适合直接粘贴进论文。
