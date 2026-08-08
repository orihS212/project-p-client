from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from config import DATABASE_URL

ENGINE = create_engine(DATABASE_URL, isolation_level="AUTOCOMMIT", connect_args={"connect_timeout": 10})
SessionLocal = sessionmaker(bind=ENGINE)
