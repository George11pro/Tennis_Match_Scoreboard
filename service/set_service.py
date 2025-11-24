from service.game_service import GameService, GameServiceTieBreak


class SetService:
    def __init__(self):
        self.games_score = {"player_1": 0, "player_2": 0}
        self.current_game = GameService()
        self.set_winner = None
        self.tie_break_mode = False

    def add_point(self, player: str):

        # Добавляет очко в текущем гейме. Если гейм завершен, обновляет счёт сета.

        if player not in ("player_1", "player_2"):
            raise ValueError(f"Недопустимый игрок: {player}")

        # Убедимся, что текущий гейм существует
        if not hasattr(self, 'current_game') or self.current_game is None:
            if self.tie_break_mode:
                self.current_game = GameServiceTieBreak()
            else:
                self.current_game = GameService()

        # Добавляем очко в текущий гейм
        game_finished = self.current_game.update_score(player)

        if game_finished:
            # Обновляем счет геймов
            winner = self.current_game.player_winner
            if winner:
                self.games_score[winner] += 1

            # Проверяем, нужно ли активировать тай-брейк
            if (self.games_score["player_1"] == 6 and
                    self.games_score["player_2"] == 6 and
                    not self.tie_break_mode):
                self.tie_break_mode = True
                self.current_game = GameServiceTieBreak()
            elif not self.is_set_finished():
                # Начинаем новый гейм
                self.current_game = GameService()

    def update_set_result(self):

        # Обновляет счёт по геймам после завершения текущего гейма

        winner = self.current_game.player_winner
        if winner:
            self.games_score[winner] += 1

    def is_set_finished(self):

        # Проверяет, завершён ли сет: 6+ геймов и разница ≥ 2, либо победа в тайбрейке

        p1 = self.games_score["player_1"]
        p2 = self.games_score["player_2"]

        if self.tie_break_mode and self.current_game.player_winner:
            self.set_winner = self.current_game.player_winner
            return True

        if (p1 >= 6 or p2 >= 6) and abs(p1 - p2) >= 2:
            self.set_winner = "player_1" if p1 > p2 else "player_2"
            return True

        return False

    def to_dict(self):
        # Преобразует состояние сета в словарь
        return {
            "games_score": self.games_score,
            "tie_break_mode": self.tie_break_mode,
            "set_winner": self.set_winner,
            "current_game": self.current_game.to_dict() if hasattr(self.current_game, 'to_dict') else {
                "player_1_score": getattr(self.current_game, 'player_1_score', 0),
                "player_2_score": getattr(self.current_game, 'player_2_score', 0),
                "player_winner": getattr(self.current_game, 'player_winner', None)
            }
        }

    def display_score(self):
        # Выводит текущий счёт сета и гейма
        print("Счёт по геймам: Player 1 -", self.games_score["player_1"],
              ", Player 2 -", self.games_score["player_2"])

        if self.set_winner:
            print(f"Сет завершён. Победитель: {self.set_winner.replace('_', ' ').title()}")
        else:
            print("Счёт текущего гейма:")
            self.current_game.demonstrate_score()

    def load_state(self, state: dict):
        # Восстанавливает SetService из состояния-словаря.
        self.games_score = state.get("games_score", {"player_1": 0, "player_2": 0})
        self.tie_break_mode = state.get("tie_break_mode", False)
        self.set_winner = state.get("set_winner")
        curr_game_dict = state.get("current_game", {})
        # Инициализируем правильный объект для текущего гейма
        if self.tie_break_mode:
            self.current_game = GameServiceTieBreak()
        else:
            self.current_game = GameService()
        self.current_game.load_state(curr_game_dict)