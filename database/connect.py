from sqlmodel import SQLModel, create_engine as sqlmodel_create_engine
from database import models  # Import SQL models


# Creates connection with PostgreSQL backend.
def create_engine(url):
    return sqlmodel_create_engine(url)


# Create all tables that don't exist yet (safe for startup)
def create_db_and_tables(engine):
    SQLModel.metadata.create_all(engine)


# Reset all tables (destructive; intended for local/dev reset)
def clear_db_and_tables(engine):
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)
