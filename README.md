# AI 学习助手

一个基于 RAG（检索增强生成）的文档问答 Web 应用。
用户上传学习资料后，可以提问并查看回答所依据的原文，
同时将问答历史保存到 MySQL。

## 主要功能

- 上传 UTF-8 TXT 和文字版 PDF。
- 对资料分段，使用向量相似度检索相关内容。
- 调用 DeepSeek 根据检索资料生成回答。
- 展示参考段落、相似度和处理耗时。
- 保存并查看最近五条问答历史。
- 将资料正文和文件信息保存到本地 JSON 文件。

## 技术栈

- Python、FastAPI、Uvicorn
- SentenceTransformers
- DeepSeek API（通过 OpenAI Python SDK 调用）
- MySQL、SQLAlchemy、PyMySQL
- HTML、CSS、JavaScript

## 工作流程

上传资料 → 提取文字 → 分段 → 计算资料向量

用户提问 → 计算问题向量 → 检索相关段落
→ 调用 DeepSeek → 保存问答历史 → 返回答案与来源

## 主要文件

- main.py：网页入口和 HTTP 接口。
- qa_service.py：资料处理、检索与模型调用。
- database.py：数据库连接配置。
- models.py：ORM 模型。
- history_service.py：问答历史的保存与查询。
- index.html：前端页面。
- current_document.json：上传后保存的资料记录。
- notes.txt：没有已保存资料时使用的默认资料。

## 当前本机启动方法

前提：
- 项目虚拟环境已安装所需依赖。
- MySQL 服务正在运行。
- 已创建 student_db 数据库和 qa_history_practice 表。

在 PowerShell 中执行：

```powershell
cd D:\PythonProject\AIStudyAssistant

$env:DEEPSEEK_API_KEY = '替换成你的密钥'
$env:MYSQL_PASSWORD = '替换成你的数据库密码'

& ".\.venv\Scripts\python.exe" -m uvicorn main:app --port 8001
```

以上只填写本地真实值，不将密钥或密码保存到仓库。

等待启动完成且没有报错退出后访问：

- 首页：http://127.0.0.1:8001/
- 接口文档：http://127.0.0.1:8001/docs

保持终端运行；按 Ctrl + C 停止服务。
当前启动命令未开启自动重载，修改 Python 代码后需要重启。

若出现 WinError 10048，表示端口已被占用。
先停止之前启动的学习助手服务，不要重复启动。

## 当前限制

- 当前面向本机、单用户使用，没有账号或权限隔离。
- 一次维护一份当前资料，上传新资料会替换它。
- 不支持扫描版 PDF 的 OCR。
- 每次提问独立处理，历史记录不参与模型上下文。
- 向量在内存中使用，重启后重新计算。
- 提示词不能保证完全避免编造，回答需要结合来源核对。
- 使用单进程运行，线程锁不能协调多个服务进程。
- 历史目前沿用练习数据库和表，可能含有早期练习记录。

## 验证记录

- 已实际使用资料问答、来源展示和历史列表。
- 重复保存代码已移除，用户已确认恢复正常。
- 资料重启恢复、PDF 边界场景及回答效果仍需补充完整测试记录。
- 未开展大规模准确率或性能评测。