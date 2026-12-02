"""
Automated Test Database Isolation Utility
=========================================
Ensures that all test executions run against isolated temporary copies of the SQLite
database and never modify the production database/crop_health.db.
"""

import os
import shutil
import tempfile
import database.db as db_module

def get_real_db_path():
    """Returns the absolute path to the genuine production database file."""
    return getattr(db_module, "DEFAULT_SQLITE_DB_PATH", os.path.join(os.path.dirname(db_module.__file__), "crop_health.db"))

def create_isolated_test_db(prefix="test_db_"):
    """
    Creates an isolated copy of the production SQLite database in a temporary directory
    and redirects database.db.SQLITE_DB_PATH to this temporary copy.
    Returns (temp_dir, test_db_path, real_db_path).
    """
    real_path = get_real_db_path()
    temp_dir = tempfile.mkdtemp(prefix=prefix)
    test_db_path = os.path.join(temp_dir, "crop_health_isolated_test.db")
    if os.path.exists(real_path):
        shutil.copy2(real_path, test_db_path)
    db_module.SQLITE_DB_PATH = test_db_path
    return temp_dir, test_db_path, real_path

def cleanup_isolated_test_db(temp_dir, real_db_path):
    """
    Restores the real database path and safely deletes the temporary directory and test database.
    """
    db_module.SQLITE_DB_PATH = real_db_path
    if temp_dir and os.path.exists(temp_dir):
        shutil.rmtree(temp_dir, ignore_errors=True)

