"""Initial commerce tables. Names are prefixed to prevent collision with historical warehouse."""
from alembic import op
from db import m
revision="0001_operational"
down_revision=None
branch_labels=None
depends_on=None
def upgrade():
    m.create_all(op.get_bind(),checkfirst=False)
def downgrade():
    m.drop_all(op.get_bind(),checkfirst=False)
