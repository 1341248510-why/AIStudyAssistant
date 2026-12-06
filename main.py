from fastapi import FastAPI, HTTPException, UploadFile, File
from qa_service import get_retrieval_settings
from qa_service import update_document
from pydantic import BaseModel, Field
from pathlib import Path
import os
import logging
from sqlalchemy.exc import SQLAlchemyError
from database import create_db_engine
from history_service import save_history, get_recent_history
from io import BytesIO
from qa_service import get_document_info
import json
from datetime import datetime
from pypdf import PdfReader
from fastapi.responses import FileResponse
from openai import APIError
from qa_service import answer_question

app = FastAPI(title="AI 学习助手")
logger = logging.getLogger(__name__)

mysql_password = os.environ.get("MYSQL_PASSWORD")

if not mysql_password:
    raise ValueError("请先在启动终端设置 MYSQL_PASSWORD")

db_engine = create_db_engine(mysql_password)
BASE_DIR = Path(__file__).resolve().parent
DOCUMENT_INFO_PATH = BASE_DIR / "document_info.json"

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(BASE_DIR / "index.html")

class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
@app.post("/ask", summary="根据学习资料回答问题")
def ask_question(data: QuestionRequest):
    question = data.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="问题不能全是空格"
        )

    try:
        result = answer_question(question)
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc
    except APIError as exc:
        raise HTTPException(
            status_code=502,
            detail="模型服务调用失败，请检查网络、密钥或平台额度"
        ) from exc

    history_saved = False

    try:
        save_history(
            db_engine,
            question=question,
            answer=result["answer"]
        )
        history_saved = True
    except SQLAlchemyError:
        logger.exception("回答已生成，但保存问答历史失败")

    return {
        "question": question,
        "answer": result["answer"],
        "sources": result["sources"],
        "timing": result["timing"],
        "history_saved": history_saved
    }


@app.post("/documents/upload", summary="上传 TXT 或 PDF 学习资料")
def upload_document(file: UploadFile = File(...)):
    try:
        filename = file.filename or ""
        suffix = Path(filename).suffix.lower()

        if suffix not in (".txt", ".pdf"):
            raise HTTPException(
                status_code=400,
                detail="目前只支持 TXT 或 PDF 文件"
            )

        # 文件最大 5 MB
        max_size = 5 * 1024 * 1024
        raw = file.file.read(max_size + 1)

        if len(raw) > max_size:
            raise HTTPException(
                status_code=400,
                detail="文件不能超过 5 MB"
            )

        if suffix == ".txt":
            # TXT：直接把字节转换成文字
            try:
                content = raw.decode("utf-8-sig")
            except UnicodeDecodeError:
                raise HTTPException(
                    status_code=400,
                    detail="TXT 文件需要使用 UTF-8 编码"
                )
        else:
            # PDF：逐页提取文字
            try:
                reader = PdfReader(BytesIO(raw))

                if reader.is_encrypted:
                    raise HTTPException(
                        status_code=400,
                        detail="目前不支持加密 PDF"
                    )

                if len(reader.pages) > 20:
                    raise HTTPException(
                        status_code=400,
                        detail="练习版暂时只支持不超过 20 页的 PDF"
                    )

                texts = []

                for page in reader.pages:
                    text = page.extract_text() or ""
                    texts.append(text)

                content = "\n\n".join(texts)

            except HTTPException:
                raise
            except Exception as error:
                print(f"PDF 解析失败：{type(error).__name__}")
                raise HTTPException(
                    status_code=400,
                    detail="无法解析 PDF，请检查文件是否有效或损坏"
                )

        if not content.strip():
            raise HTTPException(
                status_code=400,
                detail="没有提取到有效文字；图片或扫描版 PDF 需要文字识别"
            )

        if len(content) > 100_000:
            raise HTTPException(
                status_code=400,
                detail="文字过多，请先用较短的资料测试"
            )

        count = update_document(content, filename)
        return {
            "message": "资料更新成功",
            "filename": filename,
            "chunk_count": count
        }

    finally:
        file.file.close()

@app.get("/documents/current", summary="查看当前资料信息")
def get_current_document():
    return get_document_info()

@app.get("/settings/retrieval")
def read_retrieval_settings():
    from qa_service import RETRIEVAL_TOP_K

    return {"top_k": RETRIEVAL_TOP_K}

@app.get("/history", summary="查看最近五条问答")
def read_history():
    try:
        records = get_recent_history(db_engine)
    except SQLAlchemyError:
        logger.exception("读取问答历史失败")
        raise HTTPException(
            status_code=503,
            detail="暂时无法读取问答历史，请稍后重试"
        )

    return {"items": records}