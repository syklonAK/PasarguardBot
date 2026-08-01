"""add referral settings section and referral rewards table

Revision ID: a1c7f4e2b9d3
Revises: 6dbb6a2ebe16
Create Date: 2026-08-01 11:20:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


# revision identifiers, used by Alembic.
revision: str = 'a1c7f4e2b9d3'
down_revision: Union[str, None] = '6dbb6a2ebe16'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _has_column(inspector, table: str, column: str) -> bool:
    return any(col['name'] == column for col in inspector.get_columns(table))


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)

    if not _has_column(inspector, 'settings', 'referral_settings'):
        op.add_column('settings', sa.Column('referral_settings', sa.JSON(), nullable=True))
        bind.execute(sa.text("UPDATE settings SET referral_settings = '{}' WHERE referral_settings IS NULL"))
        if bind.dialect.name != 'sqlite':
            op.alter_column('settings', 'referral_settings', existing_type=sa.JSON(), nullable=False)

    if 'referral_rewards' not in inspector.get_table_names():
        op.create_table(
            'referral_rewards',
            sa.Column('id', sa.BigInteger().with_variant(sa.Integer, 'sqlite'), autoincrement=True, nullable=False),
            sa.Column('user_id', sa.BigInteger(), nullable=False),
            sa.Column('service_code', sa.BigInteger(), nullable=True),
            sa.Column('reward_index', sa.Integer(), nullable=False, server_default=sa.text('1')),
            sa.Column('invites_used', sa.Integer(), nullable=False, server_default=sa.text('0')),
            sa.Column('created_at', sa.BigInteger(), nullable=True),
            sa.PrimaryKeyConstraint('id'),
            sa.UniqueConstraint('user_id', 'reward_index', name='uq_referral_rewards_user_index'),
        )
        op.create_index(op.f('ix_referral_rewards_user_id'), 'referral_rewards', ['user_id'], unique=False)


def downgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)

    if 'referral_rewards' in inspector.get_table_names():
        op.drop_index(op.f('ix_referral_rewards_user_id'), table_name='referral_rewards')
        op.drop_table('referral_rewards')

    if _has_column(inspector, 'settings', 'referral_settings'):
        op.drop_column('settings', 'referral_settings')
