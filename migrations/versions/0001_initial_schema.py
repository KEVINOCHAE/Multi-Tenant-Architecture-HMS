"""create initial phase 1 schema

Revision ID: 0001_initial_schema
Revises:
"""

from alembic import op

from app import models  # noqa: F401
from app.extensions import db


revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    db.metadata.create_all(bind=op.get_bind())


def downgrade():
    db.metadata.drop_all(bind=op.get_bind())
