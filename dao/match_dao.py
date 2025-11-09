# dao/match_dao.py

from sqlalchemy.orm import Session
from db.model import Match as MatchModel
from dto.match_dto import MatchDTO

class MatchDAO:
    def __init__(self, db_session: Session):
        self.db = db_session

    def get_by_id(self, match_id: int) -> MatchDTO:
        match = self.db.query(MatchModel).filter(MatchModel.id == match_id).first()
        return MatchDTO.from_orm(match) if match else None

    def add(self, dto: MatchDTO) -> MatchDTO:
        match = MatchModel(
            player1_id=dto.player1_id,
            player2_id=dto.player2_id,
            current_set=dto.current_set,
            sets_score1=dto.sets_score1,
            sets_score2=dto.sets_score2,
            score=dto.score
        )
        self.db.add(match)
        self.db.commit()
        self.db.refresh(match)
        return MatchDTO.from_orm(match)

    def update(self, dto: MatchDTO) -> MatchDTO:
        match = self.db.query(MatchModel).filter(MatchModel.id == dto.id).first()
        if match:
            match.current_set = dto.current_set
            match.sets_score1 = dto.sets_score1
            match.sets_score2 = dto.sets_score2

            if dto.score is not None:
                match.score = dto.score
            else:
                print(f"⚠️ dto.score is None при обновлении матча id={dto.id}")

            if hasattr(dto, 'winner_id') and dto.winner_id:
                match.winner_id = dto.winner_id
            self.db.commit()
            self.db.refresh(match)
        return MatchDTO.from_orm(match)

    def get_finished_matches(self):
        matches = self.db.query(MatchModel).filter(MatchModel.winner_id.isnot(None)).all()
        return [MatchDTO.from_orm(m) for m in matches]
