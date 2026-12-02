"""
Tests Package Initialization
============================
Enforces global database isolation during test discovery.
Ensures that all tests write to a temporary isolated SQLite database
and never modify the genuine production database.
"""

import os
import shutil
import tempfile
import database.db as db_module

_GLOBAL_TEMP_DIR = None
_GLOBAL_REAL_DB_PATH = None

def setUpModule():
    """Package-level setup: initializes an isolated temporary test database."""
    global _GLOBAL_TEMP_DIR, _GLOBAL_REAL_DB_PATH
    real_path = getattr(db_module, "DEFAULT_SQLITE_DB_PATH", os.path.join(os.path.dirname(db_module.__file__), "crop_health.db"))
    _GLOBAL_REAL_DB_PATH = real_path
    _GLOBAL_TEMP_DIR = tempfile.mkdtemp(prefix="global_unittest_db_")
    test_db_path = os.path.join(_GLOBAL_TEMP_DIR, "crop_health_package_test.db")
    if os.path.exists(real_path):
        shutil.copy2(real_path, test_db_path)
    db_module.SQLITE_DB_PATH = test_db_path
    os.environ["SQLITE_DB_PATH"] = test_db_path

def tearDownModule():
    """Package-level teardown: restores real database path and cleans up temporary directory."""
    global _GLOBAL_TEMP_DIR, _GLOBAL_REAL_DB_PATH
    if _GLOBAL_REAL_DB_PATH:
        db_module.SQLITE_DB_PATH = _GLOBAL_REAL_DB_PATH
        os.environ.pop("SQLITE_DB_PATH", None)
    if _GLOBAL_TEMP_DIR and os.path.exists(_GLOBAL_TEMP_DIR):
        shutil.rmtree(_GLOBAL_TEMP_DIR, ignore_errors=True)

