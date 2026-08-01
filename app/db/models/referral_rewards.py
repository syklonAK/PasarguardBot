from sqlalchemy import BigInteger, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ReferralReward(Base):
    """Free config granted to a user for reaching the referral threshold."""

    __tablename__ = "referral_rewards"
    __table_args__ = (UniqueConstraint("user_id", "reward_index", name="uq_referral_rewards_user_index"),)

    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    user_id: Mapped[int] = mapped_column(BigInteger, index=True)
    service_code: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    reward_index: Mapped[int] = mapped_column(Integer, default=1)
    invites_used: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[int | None] = mapped_column(BigInteger, nullable=True)

    def __repr__(self):
        return f"<ReferralReward(user_id={self.user_id}, service_code={self.service_code})>"
