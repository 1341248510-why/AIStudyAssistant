from sqlalchemy.orm import Session
from sqlalchemy import select
from models import QuestionHistory


def save_history(engine, question, answer):
    with Session(engine) as session:
        with session.begin():
            record = QuestionHistory(
                question=question,
                answer=answer
            )

            session.add(record)

def get_recent_history(engine):
    with Session(engine) as session:
        statement = (
            select(QuestionHistory)
            .order_by(QuestionHistory.id.desc())
            .limit(5)
        )

        records = session.scalars(statement).all()

        return [
            {
                "id": record.id,
                "question": record.question,
                "answer": record.answer
            }
            for record in records
        ]