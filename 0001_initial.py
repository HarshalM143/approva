from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("username", sa.String(40), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("pwd", sa.String(255), nullable=False),
        sa.Column("role", sa.String(20), nullable=False, server_default="requester"),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("made", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_users_username", "users", ["username"], unique=True)
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_table("reqs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(160), nullable=False),
        sa.Column("kind", sa.String(30), nullable=False),
        sa.Column("amount", sa.Float(), nullable=False),
        sa.Column("owner_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("step", sa.Integer(), nullable=False),
        sa.Column("made", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_reqs_owner_id", "reqs", ["owner_id"])
    op.create_index("ix_reqs_status", "reqs", ["status"])
    op.create_table("hops",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("req_id", sa.Integer(), sa.ForeignKey("reqs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("pos", sa.Integer(), nullable=False),
        sa.Column("who_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.UniqueConstraint("req_id", "pos"))
    op.create_index("ix_hops_req_id", "hops", ["req_id"])
    op.create_index("ix_hops_who_id", "hops", ["who_id"])
    op.create_table("logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("req_id", sa.Integer(), sa.ForeignKey("reqs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("actor_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("action", sa.String(20), nullable=False),
        sa.Column("note", sa.Text(), nullable=False),
        sa.Column("at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_logs_req_id", "logs", ["req_id"])
    op.create_index("ix_logs_actor_id", "logs", ["actor_id"])

def downgrade():
    op.drop_table("logs")
    op.drop_table("hops")
    op.drop_table("reqs")
    op.drop_table("users")
