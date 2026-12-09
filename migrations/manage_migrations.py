"""Standalone database initialization and schema verification script."""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from extensions import db
from migrations.seed import seed_demo_data


def init_and_seed():
    """Initialize all SQLite tables and populate demo dataset if empty."""
    application = create_app("development")
    with application.app_context():
        db.create_all()
        seed_demo_data()
        print("SkillProof SQLite database initialized and seeded successfully.")


if __name__ == "__main__":
    init_and_seed()
