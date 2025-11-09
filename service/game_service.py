class GameService:
    def __init__(self):
        self.player_1_score = 0
        self.player_2_score = 0

        self.result_score = {"player_1": 0, "player_2": 0}
        self.player_winner = None  # 'player_1' или 'player_2'

        self.scoring_point = {
            0: 0,
            1: 15,
            2: 30,
            3: 40,
        }

    def update_score(self, player: str):
        """
        Метод для добавления очков в гейме
        """
        if player not in ("player_1", "player_2"):
            raise ValueError("Игрок должен быть 'player_1' или 'player_2'")

        if player == "player_1":
            self.player_1_score += 1
        else:
            self.player_2_score += 1

        self.result_score[player] += 1
        return self.end_point()

    def _has_winner(self, p1, p2, min_points=4):
        if (p1 >= min_points or p2 >= min_points) and abs(p1 - p2) >= 2:
            self.player_winner = "player_1" if p1 > p2 else "player_2"
            return True
        return False

    def end_point(self):
        return self._has_winner(self.player_1_score, self.player_2_score, min_points=4)

    def change_score(self):
        """
        Возвращает текстовое представление счёта согласно теннисным правилам
        """
        p1 = self.player_1_score
        p2 = self.player_2_score

        if self._has_winner(p1, p2):
            return f"Гейм - Победа {self.player_winner.replace('_', ' ').title()}"

        if p1 >= 3 and p2 >= 3:
            if p1 == p2:
                return "Счёт: Ровно"
            elif p1 == p2 + 1:
                return "Счёт: Больше у Player 1"
            elif p2 == p1 + 1:
                return "Счёт: Больше у Player 2"

        # Обычный счёт
        score_p1 = self.scoring_point.get(p1, self.scoring_point[3])
        score_p2 = self.scoring_point.get(p2, self.scoring_point[3])

        return f"Счёт: Player 1 - {score_p1}, Player 2 - {score_p2}"

    def demonstrate_score(self):
        """
        Печатает текущий счёт
        """
        print(self.change_score())

    def to_dict(self):
        return {
            "player_1_score": self.player_1_score,
            "player_2_score": self.player_2_score,
            "player_winner": self.player_winner,
            "result_score": self.result_score,
            "current_score_display": self.change_score()
        }

    def load_state(self, state: dict):
        """Восстанавливает GameService из состояния-словаря."""
        self.player_1_score = state.get("player_1_score", 0)
        self.player_2_score = state.get("player_2_score", 0)
        self.player_winner = state.get("player_winner")
        self.result_score = state.get("result_score", {"player_1": 0, "player_2": 0})


class GameServiceTieBreak(GameService):
    """
    Тайбрейк до 7 очков с разницей минимум в 2
    """
    def end_point(self):
        p1 = self.player_1_score
        p2 = self.player_2_score

        if (p1 >= 7 or p2 >= 7) and abs(p1 - p2) >= 2:
            self.player_winner = "player_1" if p1 > p2 else "player_2"
            return True

        return False

    def to_dict(self):
        """Преобразует состояние гейма в словарь с защитой от None"""
        return {
            "player_1_score": getattr(self, 'player_1_score', 0),
            "player_2_score": getattr(self, 'player_2_score', 0),
            "player_winner": getattr(self, 'player_winner', None),
            "result_score": getattr(self, 'result_score', {"player_1": 0, "player_2": 0}),
            "current_score_display": self.change_score() if hasattr(self, 'change_score') else "Счёт: 0-0"
        }

    def change_score(self):
        if self.end_point():
            return f"Тайбрейк - Победа {self.player_winner.replace('_', ' ').title()}"
        return f"Тайбрейк: Player 1 - {self.player_1_score}, Player 2 - {self.player_2_score}"

    def load_state(self, state: dict):
        """Восстанавливает GameService из состояния-словаря."""
        self.player_1_score = state.get("player_1_score", 0)
        self.player_2_score = state.get("player_2_score", 0)
        self.player_winner = state.get("player_winner")
        self.result_score = state.get("result_score", {"player_1": 0, "player_2": 0})



