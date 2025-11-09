from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Создаем папку для БД если не существует
os.makedirs("db", exist_ok=True)

# Указываем SQLite файл
DATABASE_URL = "sqlite:///db/database.db"

# Создание движка
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # Только для SQLite
)

# Сессия для работы с БД
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для моделей
Base = declarative_base()

# Функция инициализации (создание таблиц вручную)
def init_db():
    import db.model  # Важно: подтягивает модели, чтобы Base знал о них
    Base.metadata.create_all(bind=engine)
