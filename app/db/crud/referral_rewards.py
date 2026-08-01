from sqlalchemy import delete, func, update
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.future import select

from app.db.base import AsyncSessionLocal as Session
from app.db.models.referral_rewards import ReferralReward
from app.logger import get_logger

log = get_logger(__name__)


class ReferralRewardCRUD:
    async def reserve_reward(self, user_id: int, reward_index: int, invites_used: int, created_at: int) -> int | None:
        """Claim the reward slot before the config is built. None when it is already taken."""
        async with Session() as session:
            try:
                reward = ReferralReward(
                    user_id=user_id,
                    reward_index=reward_index,
                    invites_used=invites_used,
                    created_at=created_at,
                )
                session.add(reward)
                await session.commit()
                return reward.id
            except IntegrityError:
                await session.rollback()
                log.info("Referral reward slot %s already taken for user %s", reward_index, user_id)
                return None
            except SQLAlchemyError as e:
                await session.rollback()
                log.error("Error reserving referral reward: %s", e)
                return None

    async def set_reward_service(self, reward_id: int, service_code: int) -> None:
        async with Session() as session:
            try:
                await session.execute(
                    update(ReferralReward).where(ReferralReward.id == reward_id).values(service_code=service_code)
                )
                await session.commit()
            except SQLAlchemyError as e:
                await session.rollback()
                log.error("Error updating referral reward service: %s", e)

    async def delete_reward(self, reward_id: int) -> None:
        async with Session() as session:
            try:
                await session.execute(delete(ReferralReward).where(ReferralReward.id == reward_id))
                await session.commit()
            except SQLAlchemyError as e:
                await session.rollback()
                log.error("Error deleting referral reward: %s", e)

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
