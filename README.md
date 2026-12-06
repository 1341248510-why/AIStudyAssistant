# AI 学习助手

一个基于 RAG（检索增强生成）的文档问答 Web 应用。

用户上传学习资料后，可以提问、查看回答依据的原文，并将问答历史保存到 MySQL。

## 项目演示

![学习助手问答与来源展示](docs/demo.png)

## 主要功能

- 上传 UTF-8 TXT 和文字版 PDF。
- 对资料分段，使用向量相似度检索相关内容。
- 调用 DeepSeek，根据检索资料生成回答。
- 展示参考段落、相似度、检索与生成耗时。
- 保存问答历史，并展示最近五条记录。
- 将当前资料保存到本地，启动时读取并重新计算向量。
- 对不支持的格式、空内容、超限文件等情况返回错误提示。

## 技术栈

- Python、FastAPI、Uvicorn、Pydantic
- SentenceTransformers
- DeepSeek API，通过 OpenAI Python SDK 调用
- MySQL、SQLAlchemy、PyMySQL
- HTML、CSS、JavaScript

## 工作流程

上传资料 → 提取文字 → 文档分段 → 计算资料向量

用户提问 → 计算问题向量 → 检索相关段落
→ 调用 DeepSeek → 保存问答历史 → 返回答案与来源

## 主要文件

## 主要文件

| 文件 | 用途 |
| main.py | 网页入口和 HTTP 接口 |
| qa_service.py | 资料处理、检索与模型调用 |
| database.py | 数据库连接配置 |
| models.py | 问答历史 ORM 模型 |
| history_service.py | 问答历史的保存与查询 |
| index.html | 前端页面 |
| init_db.sql | 初始化数据库与问答历史表 |
| requirements.txt | Python 依赖清单 |
| notes.txt | 没有已保存资料时使用的默认资料 |
| current_document.json | 上传后生成的本地资料记录，不提交到 Git |
| evaluation/ | 检索评测脚本、资料、题目与结果 |
| evaluation.md | 检索评测说明 |
| acceptance.md | 手工验收记录 |

## 运行环境

本机使用的环境：

- Windows
- Python 3.12.7
- MySQL 8.4

检索模型在 CPU 上运行，不要求独立显卡。

当前依赖清单来自本机环境，尚未完成全新环境安装验证。

## 安装 Python 依赖

在项目根目录打开 PowerShell，依次执行：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

第一条命令创建独立的 Python 虚拟环境。

第二条命令使用该环境中的 Python，安装 requirements.txt 中列出的依赖。

如果已有可用的虚拟环境，不必重复创建。

## 首次初始化数据库

### 1. 登录 MySQL

安装并启动 MySQL 服务后，在 PowerShell 中执行：

```powershell
mysql -u root -p
```

按提示输入本机 MySQL 密码。输入密码时不显示字符属于正常现象。

如果提示无法识别 mysql 命令，可以使用客户端的完整路径。例如：

```powershell
& "C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe" -u root -p
```

请根据实际安装位置调整路径。

登录成功后，提示符会变成 `mysql>`。

### 2. 执行初始化脚本

在 `mysql>` 后执行：

```sql
SOURCE D:/PythonProject/AIStudyAssistant/init_db.sql;
```

如果项目位于其他目录，请替换为实际脚本路径。

脚本使用 `IF NOT EXISTS` 创建数据库和表，不会清空已有记录，也不会修改已有表结构。

### 3. 检查数据表

继续在 `mysql>` 后执行：

```sql
SHOW TABLES FROM student_db;
```

表列表中应包含：

```text
qa_history_practice
```

### 4. 退出 MySQL 客户端

```sql
exit;
```

退出后返回 PowerShell，不会关闭后台的 MySQL 服务。

当前应用连接本机 `127.0.0.1:3306`，使用 `root` 用户和 `student_db` 数据库。相关配置位于 database.py。

## 配置并启动服务

在项目根目录的 PowerShell 中执行：

```powershell
$env:DEEPSEEK_API_KEY = '替换成你的DeepSeek密钥'
$env:MYSQL_PASSWORD = '替换成你的MySQL密码'

.\.venv\Scripts\python.exe -m uvicorn main:app --port 8001
```

只在本机填写真实密钥和密码，不要将它们写入代码、README 或 Git 仓库。

上述环境变量只对当前 PowerShell 会话及其启动的进程生效。重新打开终端后，需要重新设置。

### 首次加载模型

项目使用的检索模型：

```text
sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
```

首次加载时，如果本机没有模型缓存，需要联网下载模型文件，启动可能较慢。

调用 DeepSeek 生成回答需要网络连接、有效的 API 密钥和可用额度。

等待终端显示：

```text
Application startup complete
```

然后访问：

- 首页：http://127.0.0.1:8001/
- 接口文档：http://127.0.0.1:8001/docs

保持终端运行。按 `Ctrl + C` 停止服务。

当前启动命令未开启自动重载，修改 Python 代码后需要重启服务。

## 使用方法

1. 打开首页，选择并上传 TXT 或文字版 PDF。
2. 等待资料处理完成。
3. 输入与资料有关的问题。
4. 查看回答、来源段落、相似度与耗时。
5. 在历史区域查看最近五条问答记录。

上传新资料会替换当前资料。

历史问答仍会保留，但不会参与后续问题的模型上下文。

## 上传限制

- 支持 `.txt` 和 `.pdf`。
- TXT 需要使用 UTF-8 编码。
- 文件大小不超过 5 MB。
- PDF 不超过 20 页。
- 不支持加密 PDF。
- 不支持扫描版 PDF 的 OCR。
- 提取后的文字不能超过 100,000 个字符。
- 空文件或无法提取有效文字的文件会被拒绝。

## 检索评测

测试资料和脚本位于 evaluation/ 目录。

在项目根目录的 PowerShell 中执行：

```powershell
.\.venv\Scripts\python.exe evaluation/check_questions.py
.\.venv\Scripts\python.exe evaluation/check_retrieval.py
```

第一条检查题目文件能否读取，第二条运行检索评测。

检索评测使用本地向量模型，不调用 DeepSeek 生成答案。首次加载向量模型时仍可能需要联网下载。

运行结果写入：

```text
evaluation/retrieval_baseline.json
```

已保存的十题基线结果位于：

```text
evaluation/retrieval_baseline_10q.json
```

### 已记录的基线结果

- 共 10 道自建测试题，其中 8 道有答案、2 道资料无答案。
- 在 8 道有答案题上，Top-1 来源命中率为 75%（6/8）。
- 在 8 道有答案题上，Top-2 来源命中率为 100%（8/8）。
- 两道无答案题不参与上述命中率计算。

这些数字是小规模测试中的来源检索命中率，不是最终回答准确率，也不能代表复杂文档上的总体效果。

评测脚本按非空行分段，比较 Top-1 与 Top-2；应用还会对长行进行重叠窗口切分，默认检索 Top-4。因此，该基线不等同于应用完整流程的评测。

详细说明见 evaluation.md。

## 手工验收

本机已手工验证的主要场景包括：

- TXT 上传、资料问答与来源展示。
- 特定无答案问题下的信息不足提示。
- 历史记录保存、刷新展示及排序。
- 空白 TXT 上传失败后保留原资料。
- 新 TXT 替换旧资料。
- 文字版 PDF 提取与问答。
- PDF 替换旧资料后，不再根据旧资料作答。
- 前端文件类型筛选。
- 后端对不支持格式返回错误提示。

详细步骤及待确认项见 acceptance.md。

以上为少量手工功能测试，不代表全面测试。尚未开展大规模回答准确率评测、并发测试或性能压测。

## 常见问题

### 提示未设置 DEEPSEEK_API_KEY 或 MYSQL_PASSWORD

在启动服务的同一个 PowerShell 终端中设置对应环境变量，再重新启动。

### PowerShell 无法识别 mysql

使用 mysql.exe 的完整安装路径启动，参考“首次初始化数据库”。

### 启动时长时间停在加载检索模型

首次运行可能正在下载模型。检查终端输出和网络连接，不要反复启动多个服务进程。

### 出现 WinError 10048

端口可能已被占用。先停止之前运行的学习助手服务，再重新启动。

### 无法读取或保存问答历史

检查 MySQL 服务是否运行、密码是否正确，以及 student_db 中是否存在 qa_history_practice 表。

当模型回答已生成但历史保存失败时，接口仍会返回回答，并将 `history_saved` 标记为 `false`。

### PDF 没有提取到有效文字

文件可能是扫描件或图片型 PDF。当前项目不提供 OCR，请使用文字版 PDF 或 UTF-8 TXT。

## 当前限制

- 面向本机、单用户使用，没有账号系统或权限隔离。
- 一次只维护一份当前资料。
- 每次提问独立处理，不支持基于历史的多轮对话。
- 向量保存在内存中，重启后重新计算。
- 使用单进程运行，线程锁不能协调多个服务进程。
- 提示词不能保证完全避免编造，回答仍需结合来源核对。
- 历史记录沿用练习数据库和表，可能包含早期练习记录。
- 当前数据库配置面向本机开发，不是生产部署方案。