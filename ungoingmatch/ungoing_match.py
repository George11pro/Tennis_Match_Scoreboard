from typing import Dict, Optional
from service.match_service import MatchService
from dto.match_dto import MatchDTO


class UngoingMatch:
    def __init__(self):
        self.active_matches: Dict[int, MatchService] = {}
        self.match_info: Dict[int, MatchDTO] = {}

    def get_match_service(self, match_id: int) -> Optional[MatchService]:
        return self.active_matches.get(match_id)

    def get_match(self, match_id: int) -> Optional[MatchDTO]:
        """Возвращает информацию о матче по ID"""
        return self.match_info.get(match_id)

    def set_match_info(self, match_id: int, match_dto: MatchDTO, match_service: MatchService):
        """Сохраняет информацию и сервис матча"""
        self.match_info[match_id] = match_dto
        self.active_matches[match_id] = match_service

    def finish_match(self, match_id: int):
        """Завершает матч"""
        self.active_matches.pop(match_id, None)
        self.match_info.pop(match_id, None)

    def save_match_state(self, match_id: int) -> bool:
        match_service = self.get_match_service(match_id)
        match_dto = self.get_match(match_id)

        if not (match_service and match_dto):
            print(f"⚠️ Нет match_service или match_dto для match_id={match_id}")
            return False

        state = match_service.get_match_state()

        # ✅ Ключевая защита:
        if not state:
            print(f"⚠️ Не удалось получить состояние матча {match_id}: state is None")
            return False

        print(f"DEBUG: state для match_id={match_id}: {state}")

        match_dto.score = state
        sets_score = state.get("sets_score")
        if sets_score is None:
            print(f"⚠️ sets_score отсутствует в state для match_id={match_id}, устанавливаем пустой словарь")
            sets_score = {}

        match_dto.sets_score1 = sets_score.get("player_1", 0)
        match_dto.sets_score2 = sets_score.get("player_2", 0)

        if state.get("match_winner"):
            if state["match_winner"] == "player_1":
                match_dto.winner_id = match_dto.player1_id
            else:
                match_dto.winner_id = match_dto.player2_id

        return True

    def load_match_from_state(self, match_id: int, match_dto: MatchDTO) -> bool:
        """Загружает матч из сохраненного состояния"""
        if match_dto and match_dto.score:
            try:
                # Создаем новый MatchService и восстанавливаем состояние
                match_service = MatchService(best_of=match_dto.score.get('best_of', 3))
                match_service.load_state(match_dto.score)  # Восстановление!
                # Восстанавливаем состояние из сохраненных данных
                self.active_matches[match_id] = match_service
                self.match_info[match_id] = match_dto
                return True
            except Exception as e:
                print(f"Ошибка загрузки матча {match_id}: {e}")
                return False
        return False
