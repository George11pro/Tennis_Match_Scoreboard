from typing import Tuple, Any
from service.interfaces import PlayerRepository
from dto.player_dto import PlayerDTO


class PlayersService:
    """
    Сервис получения объектов игроков (PlayerOrm) через абстрактный репозиторий.
    """

    def __init__(self, repository: PlayerRepository):
        self._repository = repository

    def get_player(self, player_id: int) -> PlayerDTO:

        """
        Возвращает PlayerOrm по id или бросает исключение, если не найден.
        """
        player = self._repository.get_by_id(player_id)
        if player is None:
            raise LookupError(f"Игрок с id={player_id} не найден")
        return player

    def get_players(self, player_1_id: int, player_2_id: int) -> Tuple[PlayerDTO, PlayerDTO]:
        # Переносим вызов метода на отдельную строку и убираем комментарий в середине
        player_1, player_2 = self._repository.get_by_ids(player_1_id, player_2_id)
        # Проверяем, что оба игрока найдены
        if player_1 is None:
            raise LookupError(f"Игрок с id={player_1_id} не найден")
        if player_2 is None:
            raise LookupError(f"Игрок с id={player_2_id} не найден")
        if player_1.id == player_2.id:
            raise ValueError("Должны быть выбраны два разных игрока")

        return player_1, player_2
