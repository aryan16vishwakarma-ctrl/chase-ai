"""
Standalone database initializer for CHASE AI.
Creates all SQLite tables and seeds default company profile, settings, and 6 character presets.
"""
import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.database.session import init_db

if __name__ == "__main__":
    init_db()
    print("Database and default character presets initialized successfully!")

