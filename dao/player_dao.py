# dao/player_dao.py

from typing import Optional, Tuple, List
from sqlalchemy.orm import Session
from db.model import Player as PlayerModel
from service.interfaces import PlayerRepository
from dto.player_dto import PlayerDTO, PlayerCreateDTO

class PlayerDAO(PlayerRepository):
    def __init__(self, db_session: Session):
        self.db = db_session

    def get_by_id(self, player_id: int) -> Optional[PlayerDTO]:
        player = self.db.query(PlayerModel).filter(PlayerModel.id == player_id).first()
        return PlayerDTO.from_orm(player) if player else None

    def get_by_ids(self, player1_id: int, player2_id: int) -> Tuple[Optional[PlayerDTO], Optional[PlayerDTO]]:
        p1 = self.get_by_id(player1_id)
        p2 = self.get_by_id(player2_id)
        return p1, p2

    def add(self, player_create_dto: PlayerCreateDTO) -> PlayerDTO:
        player = PlayerModel(name=player_create_dto.name)
        self.db.add(player)
        self.db.commit()
        self.db.refresh(player)
        return PlayerDTO.from_orm(player)

    def get_all(self) -> List[PlayerDTO]:
        players = self.db.query(PlayerModel).all()
        return [PlayerDTO.from_orm(p) for p in players]

    def find_by_name(self, name: str) -> Optional[PlayerDTO]:
        player = self.db.query(PlayerModel).filter(PlayerModel.name == name).first()
        return PlayerDTO.from_orm(player) if player else None
    # Можно добавить find_by_name и др.
