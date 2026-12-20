from alembic import op
import sqlalchemy as sa

revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('users', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('username', sa.String(50), nullable=False), sa.Column('password_hash', sa.String(255), nullable=False))
    op.create_index('ix_users_username', 'users', ['username'], unique=True)
    op.create_table('chat_sessions', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False), sa.Column('created_at', sa.DateTime(timezone=True), nullable=False))
    op.create_index('ix_chat_sessions_user_id', 'chat_sessions', ['user_id'])
    op.create_table('messages', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('session_id', sa.Integer(), sa.ForeignKey('chat_sessions.id', ondelete='CASCADE'), nullable=False), sa.Column('sender', sa.String(10), nullable=False), sa.Column('text', sa.Text(), nullable=False), sa.Column('created_at', sa.DateTime(timezone=True), nullable=False))
    op.create_index('ix_messages_session_id', 'messages', ['session_id'])

def downgrade():
    op.drop_index('ix_messages_session_id', table_name='messages')
    op.drop_table('messages')
    op.drop_index('ix_chat_sessions_user_id', table_name='chat_sessions')
    op.drop_table('chat_sessions')
    op.drop_index('ix_users_username', table_name='users')
    op.drop_table('users')
