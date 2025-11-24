from typing import Dict, List, Optional
from service.set_service import SetService


class MatchService:
    """
    Сервис подсчёта очков в матче.
    Управляет последовательностью сетов, итоговым счётом по сетам и победителем матча.
    """

    def __init__(self, best_of: int = 3):
        """
        :param best_of: кол-во сетов в формате best-of (1, 3 или 5). Для победы нужно взять majority.
        """
        if best_of not in (1, 3, 5):
            raise ValueError("best_of должен быть 1, 3 или 5")

        self.best_of: int = best_of
        self.sets_to_win: int = best_of // 2 + 1

        self.sets_score: Dict[str, int] = {"player_1": 0, "player_2": 0}
        self.completed_sets: List[SetService] = []

        self.current_set = SetService()
        self.match_winner: Optional[str] = None  # 'player_1' или 'player_2'

    def add_point(self, player: str) -> bool:
        """
        Добавить очко одному из игроков в рамках текущего сета.
        Возвращает True, если матч завершён после этого розыгрыша.
        """
        if self.match_winner:
            return True

        # Убедимся, что текущий сет существует
        if not hasattr(self, 'current_set') or self.current_set is None:
            self.current_set = SetService()

        # Добавляем очко в текущий сет
        self.current_set.add_point(player)

        # Проверяем, завершился ли сет
        if self.current_set.is_set_finished():
            winner = self.current_set.set_winner
            if winner:
                self.sets_score[winner] += 1
                self.completed_sets.append(self.current_set)

            # Проверяем, завершился ли матч
            if self._is_match_finished():
                self.match_winner = (
                    "player_1" if self.sets_score["player_1"] > self.sets_score["player_2"] else "player_2"
                )
                return True

            # Начинаем новый сет
            self.current_set = SetService()

        return self.match_winner is not None

    # В match_service.py - улучшенный метод get_match_state
    def get_match_state(self) -> Dict:
        """Возвращает сериализуемое состояние матча с защитой от None"""
        try:
            # Безопасно сериализуем завершенные сеты
            completed_sets_data = []
            for sett in getattr(self, 'completed_sets', []):
                if hasattr(sett, 'to_dict'):
                    completed_sets_data.append(sett.to_dict())
                else:
                    # Резервный вариант
                    completed_sets_data.append({
                        "games_score": getattr(sett, 'games_score', {}),
                        "tie_break_mode": getattr(sett, 'tie_break_mode', False),
                        "set_winner": getattr(sett, 'set_winner', None)
                    })

            # Безопасно сериализуем текущий сет
            current_set_data = {}
            current_set = getattr(self, 'current_set', None)
            if current_set and hasattr(current_set, 'to_dict'):
                current_set_data = current_set.to_dict()
            elif current_set:
                # Если current_set есть, но нет to_dict, попробуем получить его атрибуты
                current_set_data = {
                    "games_score": getattr(current_set, 'games_score', {}),
                    "tie_break_mode": getattr(current_set, 'tie_break_mode', False),
                    "set_winner": getattr(current_set, 'set_winner', None),
                    "current_game": getattr(current_set, 'current_game', {}).to_dict()
                    if hasattr(getattr(current_set, 'current_game', None), 'to_dict')
                    else {}
                }

            state = {
                "best_of": getattr(self, 'best_of', 3),
                "sets_to_win": getattr(self, 'sets_to_win', 2),
                "sets_score": getattr(self, 'sets_score', {"player_1": 0, "player_2": 0}),
                "is_match_finished": getattr(self, 'match_winner', None) is not None,
                "match_winner": getattr(self, 'match_winner', None),
                "current_set": current_set_data,
                "completed_sets": completed_sets_data
            }
            return state
        except Exception as e:
            print(f"❌ Критическая ошибка в get_match_state: {e}")
            # Возвращаем минимальное рабочее состояние
            return {
                "best_of": 3,
                "sets_score": {"player_1": 0, "player_2": 0},
                "is_match_finished": False,
                "match_winner": None,
                "current_set": {},
                "completed_sets": []
            }


    def _is_match_finished(self) -> bool:
        """
        Проверяет, взял ли кто-то достаточное количество сетов для победы.
        """
        p1_sets = self.sets_score.get("player_1", 0)
        p2_sets = self.sets_score.get("player_2", 0)
        return p1_sets >= self.sets_to_win or p2_sets >= self.sets_to_win


    def display_score(self) -> None:
        """
        Выводит текущий счёт матча по сетам и делегирует вывод счета текущего сета.
        """
        print(
            "Счёт по сетам: Player 1 -",
            self.sets_score["player_1"],
            ", Player 2 -",
            self.sets_score["player_2"],
        )

        if self.match_winner:
            print(f"Матч завершён. Победитель: {self.match_winner.replace('_', ' ').title()}")
        else:
            print("Текущий сет:")
            self.current_set.display_score()

    def get_state(self) -> Dict[str, object]:
        """
        Возвращает состояние матча в виде словаря (удобно для Presenter/View).
        """
        return {
            "best_of": self.best_of,
            "sets_to_win": self.sets_to_win,
            "sets_score": dict(self.sets_score),
            "is_match_finished": self.match_winner is not None,
            "match_winner": self.match_winner,
            "current_set": {
                "games_score": dict(self.current_set.games_score),
                "tie_break_mode": bool(getattr(self.current_set, "tie_break_mode", False)),
                "set_winner": self.current_set.set_winner,
                "current_game_score": self.current_set.current_game.change_score(),
            },
            "completed_sets_count": len(self.completed_sets),
        }

    def load_state(self, state: dict):
        """Восстанавливает MatchService из состояния-словаря (и все вложенные объекты)."""
        self.best_of = state.get("best_of", 3)
        self.sets_to_win = state.get("sets_to_win", self.best_of // 2 + 1)
        self.sets_score = state.get("sets_score", {"player_1": 0, "player_2": 0})
        self.match_winner = state.get("match_winner")
        # completed_sets — последовательность SetService
        self.completed_sets = []
        for completed_set_dict in state.get("completed_sets", []):
            set_obj = SetService()
            set_obj.load_state(completed_set_dict)
            self.completed_sets.append(set_obj)
        # current_set — это dict текущего сета
        current_set_dict = state.get("current_set", {})
        self.current_set = SetService()
        self.current_set.load_state(current_set_dict)
