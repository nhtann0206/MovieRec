# Database Migrations with Alembic

This directory contains database migrations for the MovieRecs project.

## Creating a migration

```bash
# Activate virtual environment
source venv/bin/activate

# Generate a new migration with autogenerate
alembic revision --autogenerate -m "description of changes"

# Apply the migration
alembic upgrade head
```

## Migration History

- Initial database creation
- Added pgvector extension
- Added movie and user tables
- Added viewing history and reviews
- Added search history
