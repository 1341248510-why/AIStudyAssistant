import json
from pathlib import Path

from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent

# 读取测试资料和题目
content = (BASE_DIR / "notes.txt").read_text(encoding="utf-8-sig")
questions = json.loads(
    (BASE_DIR / "questions.json").read_text(encoding="utf-8-sig")
)

# 当前测试资料每行都很短，先按非空行分段
chunks = [
    line.strip()
    for line in content.splitlines()
    if line.strip()
]

if not chunks:
    raise ValueError("测试资料没有有效文字")

print("正在加载检索模型，请稍等……", flush=True)

model = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    device="cpu"
)

# 资料只计算一次向量，供所有问题使用
document_vectors = model.encode(chunks)
answerable_count = 0
top1_hits = 0
top2_hits = 0
evaluation_results = []
for item in questions:
    question_vector = model.encode([item["question"]])

    scores = model.similarity(
        question_vector,
        document_vectors
    )[0]

    top_results = scores.topk(min(2, len(chunks)))
    retrieved_chunks = [
        chunks[index]
        for index in top_results.indices.tolist()
    ]
    print()
    print(f"题目 {item['id']}：{item['question']}")

    for index, score in zip(
        top_results.indices.tolist(),
        top_results.values.tolist()
    ):
        print(f"相似度：{score:.3f}")
        print(f"检索原文：{chunks[index]}")
    if item["answerable"]:
        evidence = item["evidence"]

        hit_at_1 = evidence in retrieved_chunks[:1]
        hit_at_2 = evidence in retrieved_chunks[:2]
        answerable_count += 1

        if hit_at_1:
            top1_hits += 1

        if hit_at_2:
            top2_hits += 1
        print("Top-1 命中：", hit_at_1)
        print("Top-2 命中：", hit_at_2)
    else:
        print("本题资料无答案，不计算来源命中。")
    evaluation_results.append({
        "id": item["id"],
        "question": item["question"],
        "answerable": item["answerable"],
        "expected_evidence": item["evidence"],
        "retrieved_chunks": retrieved_chunks,
        "scores": [
            round(score, 4)
            for score in top_results.values.tolist()
        ],
        "hit_at_1": (
            item["evidence"] in retrieved_chunks[:1]
            if item["answerable"] else None
        ),
        "hit_at_2": (
            item["evidence"] in retrieved_chunks[:2]
            if item["answerable"] else None
        )
    })
    print("-" * 40)

print("\n===== 检索评测汇总 =====")
print(f"总题目数：{len(questions)}")
print(f"有答案题目数：{answerable_count}")

if answerable_count > 0:
    print(
        f"Top-1 命中率："
        f"{top1_hits}/{answerable_count} "
        f"= {top1_hits / answerable_count:.1%}"
    )

    print(
        f"Top-2 命中率："
        f"{top2_hits}/{answerable_count} "
        f"= {top2_hits / answerable_count:.1%}"
    )
else:
    print("没有可用于计算来源命中率的题目。")

report = {
    "model": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    "chunking": "按非空行分段",
    "top_k": 2,
    "total_questions": len(questions),
    "answerable_questions": answerable_count,
    "top1_hits": top1_hits,
    "top2_hits": top2_hits,
    "results": evaluation_results
}

output_path = BASE_DIR / "retrieval_baseline.json"

output_path.write_text(
    json.dumps(report, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print(f"\n评测结果已保存到：{output_path}")