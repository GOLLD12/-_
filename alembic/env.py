from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

from app import models 
from app.config import DATABASE_URL
from app.database import Base

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata
SYNC_URL = DATABASE_URL.replace("+aiosqlite", "")


def run_migrations_online() -> None:
    engine = create_engine(SYNC_URL, poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


run_migrations_online()
