"""Create applications table."""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("applications",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("company", sa.String(150), nullable=False),
        sa.Column("role", sa.String(150), nullable=False),
        sa.Column("date_applied", sa.Date(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("job_link", sa.Text()),
        sa.Column("notes", sa.Text()),
        sa.Column("resume_path", sa.String(80)),
        sa.Column("resume_name", sa.String(255)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("status IN ('Applied','Interview','Offer','Rejected')", name="valid_application_status"),
    )

def downgrade():
    op.drop_table("applications")
