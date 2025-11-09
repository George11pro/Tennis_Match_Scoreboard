from typing import Any, Optional, Protocol, Tuple


class PlayerRepository(Protocol):
    """
    Протокол (интерфейс) для работы с игроками.
    Этот контракт описывает методы, которые должен реализовать любой репозиторий.
    """

    def get_by_id(self, player_id: int) -> Optional[Any]:
        """
        Получить игрока по его ID.
        :param player_id: ID игрока
        :return: объект игрока или None, если не найден
        """

    def get_by_ids(self, player_1_id: int, player_2_id: int) -> Tuple[Optional[Any], Optional[Any]]:
        """
        Получить двух игроков по ID (для пары в матче).
        :param player_1_id: ID первого игрока
        :param player_2_id: ID второго игрока
        :return: кортеж из двух объектов или None, если не найдены
        """