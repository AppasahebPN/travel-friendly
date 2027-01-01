"""Align PostgreSQL account deletion with the Trip model."""
from alembic import op

revision = "003_trip_ownership"
down_revision = "002_production_schema"


def _replace_owner_fk(action):
    # PostgreSQL default constraint name from revision 001.
    op.drop_constraint("trips_user_id_fkey", "trips", type_="foreignkey")
    op.create_foreign_key("trips_user_id_fkey", "trips", "users",
                          ["user_id"], ["id"], ondelete=action)


def upgrade():
    _replace_owner_fk("CASCADE")


def downgrade():
    _replace_owner_fk("SET NULL")
