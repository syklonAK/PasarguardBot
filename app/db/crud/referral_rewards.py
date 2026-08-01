from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.future import select

from app.db.base import AsyncSessionLocal as Session
from app.db.models.referral_rewards import ReferralReward
from app.logger import get_logger

log = get_logger(__name__)


class ReferralRewardCRUD:
    async def create_reward(self, user_id: int, service_code: int | None, invites_used: int, created_at: int):
        async with Session() as session:
            try:
                reward = ReferralReward(
                    user_id=user_id,
                    service_code=service_code,
                    invites_used=invites_used,
                    created_at=created_at,
                )
                session.add(reward)
                await session.commit()
                return reward
            except SQLAlchemyError as e:
                await session.rollback()
                log.error("Error creating referral reward: %s", e)
                return None

    async def count_user_rewards(self, user_id: int) -> int:
        async with Session() as session:
            try:
                result = await session.execute(
                    select(func.count()).select_from(ReferralReward).filter_by(user_id=user_id)
                )
                return int(result.scalar() or 0)
            except SQLAlchemyError as e:
                log.error("Error counting referral rewards: %s", e)
                return 0

    async def count_all_rewards(self) -> int:
        async with Session() as session:
            try:
                result = await session.execute(select(func.count()).select_from(ReferralReward))
                return int(result.scalar() or 0)
            except SQLAlchemyError as e:
                log.error("Error counting referral rewards: %s", e)
                return 0

    async def get_user_rewards(self, user_id: int):
        async with Session() as session:
            try:
                result = await session.execute(
                    select(ReferralReward).filter_by(user_id=user_id).order_by(ReferralReward.created_at.desc())
                )
                return result.scalars().all()
            except SQLAlchemyError as e:
                log.error("Error reading referral rewards: %s", e)
                return []
