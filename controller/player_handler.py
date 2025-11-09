from dto.player_dto import PlayerCreateDTO, PlayerDTO
from service.players_service import PlayersService


class PlayerHandler:
    def __init__(self, player_dao, player_service: PlayersService):
        self.player_dao = player_dao
        self.player_service = player_service

    def create_player(self, name: str) -> PlayerDTO:
        # Проверяем, существует ли игрок с таким именем
        existing_player = self.player_dao.find_by_name(name)
        if existing_player:
            return existing_player

        player_create_dto = PlayerCreateDTO(name=name)
        return self.player_dao.add(player_create_dto)

    def get_player(self, player_id: int) -> PlayerDTO:
        return self.player_service.get_player(player_id)

    def get_all_players(self):
        return self.player_dao.get_all()