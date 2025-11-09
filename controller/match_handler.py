from dto.match_dto import MatchDTO
from service.match_service import MatchService
from service.players_service import PlayersService


class MatchHandler:
    def __init__(self, match_dao, player_service: PlayersService, ongoing_match):
        self.match_dao = match_dao
        self.player_service = player_service
        self.ongoing_match = ongoing_match

    def create_match(self, player1_id: int, player2_id: int, best_of: int = 3) -> MatchDTO:
        print(f"🔍 Создание матча: player1_id={player1_id}, player2_id={player2_id}")

        try:
            # Проверяем игроков с защитой от None
            player1, player2 = self.player_service.get_players(player1_id, player2_id)

            if player1 is None or player2 is None:
                raise ValueError("Один из игроков не найден")

            print(f"✅ Игроки найдены: {player1.id} - {player2.id}")

            # Создаем сервис матча
            match_service = MatchService(best_of=best_of)

            # Получаем начальное состояние с проверкой
            initial_state = match_service.get_match_state()
            if not isinstance(initial_state, dict):
                print("⚠️ Начальное состояние не является словарем, создаем пустой")
                initial_state = {}

            # Сохраняем в БД
            match_dto = MatchDTO(
                player1_id=player1.id,
                player2_id=player2.id,
                current_set=1,
                sets_score1=0,
                sets_score2=0,
                score=initial_state
            )

            saved_match = self.match_dao.add(match_dto)
            print(f"✅ Матч создан с ID: {saved_match.id}")

            # Сохраняем в ongoing матч
            self.ongoing_match.set_match_info(saved_match.id, saved_match, match_service)

            return saved_match

        except Exception as e:
            print(f"❌ Ошибка при создании матча: {e}")
            raise

    def add_point(self, match_id: int, player: str) -> bool:
        match_service = self.ongoing_match.get_match_service(match_id)
        if not match_service:
            # Пытаемся загрузить матч из БД
            match_dto = self.match_dao.get_by_id(match_id)
            if match_dto and self.ongoing_match.load_match_from_state(match_id, match_dto):
                match_service = self.ongoing_match.get_match_service(match_id)

        if not match_service:
            raise ValueError(f"Матч с id {match_id} не найден или не активен")

        is_finished = match_service.add_point(player)

        # Получаем обновленное состояние с проверкой на None
        state = match_service.get_match_state()

        if not state:
            print(f"⚠️ Пустое состояние матча для match_id={match_id} при добавлении очка")
            # Обработать ошибку, например, выбросить исключение или вернуть False
            raise ValueError("Пустое состояние матча")

        # Защитное получение данных с проверками
        completed_sets = state.get("completed_sets") or []
        current_set_number = len(completed_sets) + 1

        # Получаем информацию о матче
        match_info = self.ongoing_match.get_match(match_id)
        if not match_info:
            match_info = self.match_dao.get_by_id(match_id)
            if not match_info:
                raise ValueError("Информация о матче не найдена")

        # Защитное получение счёта сетов
        sets_score = state.get("sets_score") or {}
        sets_score1 = sets_score.get("player_1", 0)
        sets_score2 = sets_score.get("player_2", 0)

        # Формируем новый DTO
        match_dto = MatchDTO(
            id=match_id,
            player1_id=match_info.player1_id,
            player2_id=match_info.player2_id,
            current_set=current_set_number,
            sets_score1=sets_score1,
            sets_score2=sets_score2,
            score=state
        )

        # Устанавливаем победителя, если матч завершён
        match_winner = state.get("match_winner")
        if is_finished and match_winner:
            if match_winner == "player_1":
                match_dto.winner_id = match_info.player1_id
            elif match_winner == "player_2":
                match_dto.winner_id = match_info.player2_id

        # Обновляем запись в БД
        self.match_dao.update(match_dto)

        if is_finished:
            self.ongoing_match.finish_match(match_id)

        return is_finished

    def get_match(self, match_id: int) -> MatchDTO:
        return self.match_dao.get_by_id(match_id)

    def load_match(self, match_id: int) -> bool:
        """Загружает матч из БД в активные"""
        match_dto = self.match_dao.get_by_id(match_id)
        if match_dto:
            return self.ongoing_match.load_match_from_state(match_id, match_dto)
        return False