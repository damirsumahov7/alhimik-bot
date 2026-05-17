from datetime import datetime
from typing import Optional, List

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    username: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    first_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)

    registered_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False,
    )
    last_seen_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False,
    )

    total_attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    failed_attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    openings: Mapped[List["UserElement"]] = relationship(
        back_populates="user", cascade="all, delete-orphan",
    )
    attempts: Mapped[List["Attempt"]] = relationship(
        back_populates="user", cascade="all, delete-orphan",
    )
    achievements: Mapped[List["UserAchievement"]] = relationship(
        back_populates="user", cascade="all, delete-orphan",
    )

    def __repr__(self):
        return f"<User id={self.id} username={self.username!r}>"


class Element(Base):
    __tablename__ = "elements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(96), nullable=False)
    emoji: Mapped[str] = mapped_column(String(16), default="✨", nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(400), nullable=True)
    tier: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_basic: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_secret: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    image_path: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    def __repr__(self):
        return f"<Element {self.name!r} tier={self.tier}>"


class Recipe(Base):
    __tablename__ = "recipes"
    __table_args__ = (
        UniqueConstraint("first_id", "second_id", name="uq_recipe_pair"),
        Index("ix_recipe_pair", "first_id", "second_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_id: Mapped[int] = mapped_column(ForeignKey("elements.id"), nullable=False)
    second_id: Mapped[int] = mapped_column(ForeignKey("elements.id"), nullable=False)
    result_id: Mapped[int] = mapped_column(ForeignKey("elements.id"), nullable=False)

    first: Mapped["Element"] = relationship(foreign_keys=[first_id])
    second: Mapped["Element"] = relationship(foreign_keys=[second_id])
    result: Mapped["Element"] = relationship(foreign_keys=[result_id])


class UserElement(Base):
    __tablename__ = "user_elements"
    __table_args__ = (
        UniqueConstraint("user_id", "element_id", name="uq_user_element"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    element_id: Mapped[int] = mapped_column(ForeignKey("elements.id"), nullable=False)
    opened_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False,
    )

    user: Mapped["User"] = relationship(back_populates="openings")
    element: Mapped["Element"] = relationship()


class Attempt(Base):
    __tablename__ = "attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    a_name: Mapped[str] = mapped_column(String(64), nullable=False)
    b_name: Mapped[str] = mapped_column(String(64), nullable=False)
    result_name: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    was_new: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    success: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False, index=True,
    )

    user: Mapped["User"] = relationship(back_populates="attempts")


class Achievement(Base):
    __tablename__ = "achievements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    emoji: Mapped[str] = mapped_column(String(16), default="🏆", nullable=False)


class UserAchievement(Base):
    __tablename__ = "user_achievements"
    __table_args__ = (
        UniqueConstraint("user_id", "achievement_id", name="uq_user_achievement"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    achievement_id: Mapped[int] = mapped_column(
        ForeignKey("achievements.id"), nullable=False,
    )
    earned_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False,
    )

    user: Mapped["User"] = relationship(back_populates="achievements")
    achievement: Mapped["Achievement"] = relationship()


class DailyChallenge(Base):
    __tablename__ = "daily_challenges"
    __table_args__ = (
        UniqueConstraint("user_id", "date_str", name="uq_daily_per_user"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    date_str: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    element_id: Mapped[int] = mapped_column(ForeignKey("elements.id"), nullable=False)
    completed_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False,
    )


def normalize_pair(a_id, b_id):
    if a_id <= b_id:
        return a_id, b_id
    return b_id, a_id
