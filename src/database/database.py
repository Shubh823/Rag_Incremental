from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


PROJECT_FOLDER = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_FOLDER / "storage" / "knowledgehub.db"

DB_PATH.parent.mkdir(parents=True, exist_ok=True)


engine = create_engine(
    f"sqlite:///{DB_PATH}",
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()
