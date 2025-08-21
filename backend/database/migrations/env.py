from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
import sys
from pathlib import Path

# Add project root to Python path
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from backend.config.settings import settings
from backend.database.models import Base

# This is the Alembic Config object
config = context.config

# Override with our database URL
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

# Set MetaData for autogenerate support
target_metadata = Base.metadata

