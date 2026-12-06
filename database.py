from sqlalchemy import create_engine
from sqlalchemy.engine import URL


def create_db_engine(password):
    url = URL.create(
        drivername="mysql+pymysql",
        username="root",
        password=password,
        host="127.0.0.1",
        port=3306,
        database="student_db",
        query={"charset": "utf8mb4"}
    )

    return create_engine(url)