from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from .database import Base


class Venue(Base):
    __tablename__ = "venues"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    sport_type = Column(String, nullable=False, index=True)
    description = Column(String, nullable=False)
    address = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    condition = Column(String, nullable=False)

    player_statuses = relationship(
        "PlayerStatus",
        back_populates="venue",
        cascade="all, delete-orphan",
    )
    messages = relationship(
        "Message",
        back_populates="venue",
        cascade="all, delete-orphan",
    )
    games = relationship(
        "Game",
        back_populates="venue",
        cascade="all, delete-orphan",
    )


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    display_name = Column(String, nullable=False)
    age_group = Column(String, nullable=False)
    default_skill = Column(String, nullable=False)
    favorite_sport = Column(String, nullable=True)
    role = Column(String, default="user", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class PlayerStatus(Base):
    __tablename__ = "player_statuses"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, nullable=False, index=True)
    status = Column(String, nullable=False)
    skill = Column(String, nullable=False)
    age_group = Column(String, nullable=False)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    venue = relationship("Venue", back_populates="player_statuses")


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, nullable=False, index=True)
    text = Column(String, nullable=False)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    venue = relationship("Venue", back_populates="messages")
    reports = relationship(
        "Report",
        back_populates="message",
        cascade="all, delete-orphan",
    )


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    reporter_username = Column(String, nullable=False, index=True)
    message_id = Column(Integer, ForeignKey("messages.id"), nullable=False, index=True)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=False, index=True)
    reason = Column(String, nullable=False)
    comment = Column(String, nullable=True)
    status = Column(String, default="open", nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    resolved_at = Column(DateTime, nullable=True)

    message = relationship("Message", back_populates="reports")
    venue = relationship("Venue")


class Game(Base):
    __tablename__ = "games"

    id = Column(Integer, primary_key=True, index=True)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=False, index=True)
    title = Column(String, nullable=False)
    sport_type = Column(String, nullable=False, index=True)
    description = Column(String, nullable=True)
    scheduled_at = Column(DateTime, nullable=False, index=True)
    max_players = Column(Integer, nullable=False)
    required_skill = Column(String, nullable=False)
    status = Column(String, default="open", nullable=False, index=True)
    created_by_username = Column(String, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    venue = relationship("Venue", back_populates="games")
    participants = relationship(
        "GameParticipant",
        back_populates="game",
        cascade="all, delete-orphan",
    )


class GameParticipant(Base):
    __tablename__ = "game_participants"
    __table_args__ = (
        UniqueConstraint("game_id", "username", name="uq_game_participant_username"),
    )

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False, index=True)
    username = Column(String, nullable=False, index=True)
    joined_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    game = relationship("Game", back_populates="participants")
