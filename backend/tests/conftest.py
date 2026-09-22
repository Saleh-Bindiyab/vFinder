"""
tests/conftest.py
==================
Root-level pytest configuration.

Sets DATABASE_URL to an in-memory SQLite URL before any application
module is imported, so the module-level `create_engine()` in
`app/db/session.py` never tries to connect to Postgres.
"""

import os

# Must be set BEFORE any app module is imported.
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
