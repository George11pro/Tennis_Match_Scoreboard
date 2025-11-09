from pydantic import BaseModel
from typing import Optional, Dict, Any


class MatchDTO(BaseModel):
    id: Optional[int] = None
    player1_id: int
    player2_id: int
    current_set: int = 1
    sets_score1: int = 0
    sets_score2: int = 0
    score: Dict[str, Any] = {}
    winner_id: Optional[int] = None

    def to_dict(self):
        """Преобразует DTO в словарь"""
        return {
            "id": self.id,
            "player1_id": self.player1_id,
            "player2_id": self.player2_id,
            "current_set": self.current_set,
            "sets_score1": self.sets_score1,
            "sets_score2": self.sets_score2,
            "score": self.score,
            "winner_id": self.winner_id
        }

    @classmethod
    def from_orm(cls, orm_obj):
        return cls(
            id=orm_obj.id,
            player1_id=orm_obj.player1_id,
            player2_id=orm_obj.player2_id,
            current_set=orm_obj.current_set or 1,
            sets_score1=orm_obj.sets_score1 or 0,
            sets_score2=orm_obj.sets_score2 or 0,
            score=orm_obj.score or {},
            winner_id = orm_obj.winner_id
        )

class MatchCreateDTO(MatchDTO):
    pass # модель для создания матча

class MatchStateDTO(MatchDTO):
    pass # модель для отображения состояния матча

class MatchSendingDTO(MatchDTO):
    pass # для отправки счёта (геймы, сеты, очки).