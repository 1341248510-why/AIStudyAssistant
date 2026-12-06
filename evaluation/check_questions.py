import json
from pathlib import Path


# 找到这个脚本所在的文件夹
BASE_DIR = Path(__file__).resolve().parent

# 确定题目文件的位置
questions_path = BASE_DIR / "questions.json"

# 从文件读取文字
content = questions_path.read_text(encoding="utf-8-sig")

# 把 JSON 文字转换成 Python 数据
questions = json.loads(content)

print(f"共读取到 {len(questions)} 道题。")

for item in questions:
    print(f"题目编号：{item['id']}")
    print(f"问题：{item['question']}")
    print(f"参考答案：{item['expected_answer']}")
    print("-" * 30)