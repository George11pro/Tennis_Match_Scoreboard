import uuid
from sqlalchemy import Column, Integer, String, ForeignKey, JSON
from sqlalchemy.dialects.mysql import VARCHAR
from sqlalchemy.orm import relationship
from db.database import Base


class Player(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(VARCHAR(100), unique=True, nullable=False)

    matches_as_player1 = relationship("Match", foreign_keys="Match.player1_id", back_populates="player1_rel")
    matches_as_player2 = relationship("Match", foreign_keys="Match.player2_id", back_populates="player2_rel")
    matches_as_winner = relationship("Match", foreign_keys="Match.winner_id", back_populates="winner_rel")

class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True)
    uuid = Column(String(36), default=lambda: str(uuid.uuid4()), unique=True, nullable=False, index=True)
    player1_id = Column(Integer, ForeignKey("players.id"), nullable=False)
    player2_id = Column(Integer, ForeignKey("players.id"), nullable=False)
    winner_id = Column(Integer, ForeignKey("players.id"), nullable=True)  # может быть NULL до завершения
    score = Column(JSON, nullable=False, default=dict)

    # можно хранить текущие счёты, состояние, сериализованный прогресс, или связи
    # Например:
    current_set = Column(Integer, default=1)
    sets_score1 = Column(Integer, default=0)
    sets_score2 = Column(Integer, default=0)
    # храним JSON-объект (состояние счёта)

    player1_rel = relationship("Player", foreign_keys=[player1_id], back_populates="matches_as_player1")
    player2_rel = relationship("Player", foreign_keys=[player2_id], back_populates="matches_as_player2")
    winner_rel = relationship("Player", foreign_keys=[winner_id], back_populates="matches_as_winner")