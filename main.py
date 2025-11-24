import os
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse
from jinja2 import Environment, FileSystemLoader, select_autoescape

env = Environment(
    loader=FileSystemLoader("templates"),
    autoescape=select_autoescape(['html', 'xml'])
)

from db.database import init_db, SessionLocal
from dao.player_dao import PlayerDAO
from dao.match_dao import MatchDAO
from service.players_service import PlayersService
from service.match_service import MatchService
from controller.player_handler import PlayerHandler
from controller.match_handler import MatchHandler
from ungoingmatch.ungoing_match import UngoingMatch
from dto.match_dto import MatchDTO

# Инициализация базы данных
init_db()
db = SessionLocal()

# Инициализация зависимостей
player_dao = PlayerDAO(db)
match_dao = MatchDAO(db)
player_service = PlayersService(player_dao)
ongoing_match = UngoingMatch()
player_handler = PlayerHandler(player_dao, player_service)
match_handler = MatchHandler(match_dao, player_service, ongoing_match)

# Создаем папку для шаблонов если не существует
os.makedirs("templates", exist_ok=True)

# Функция форматирования теннисных очков (вынесена на верхний уровень)
def format_tennis_point(score, is_tie_break=False):
    # Форматирует числовые очки в теннисный формат
    if is_tie_break:
        return str(score)
    points_map = {0: '0', 1: '15', 2: '30', 3: '40'}
    if score <= 3:
        return points_map.get(score, str(score))
    else:
        return 'AD' if score > 3 else str(score)


class TennisHTTPRequestHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        # Инициализируем зависимости (передаем объекты)
        self.player_dao = player_dao  # Добавляем player_dao в экземпляр класса
        self.match_dao = match_dao
        self.player_service = player_service
        self.ongoing_match = ongoing_match
        self.player_handler = player_handler
        self.match_handler = match_handler
        super().__init__(*args, **kwargs)

    def _send_response(self, content, content_type="text/html", status=200):
        self.send_response(status)
        self.send_header("Content-type", f"{content_type}; charset=utf-8")
        self.end_headers()
        self.wfile.write(content.encode("utf-8"))

    def _send_html(self, html, status=200):
        self._send_response(html, "text/html", status)

    def _send_json(self, data, status=200):
        # Преобразуем данные в сериализуемый формат
        serializable_data = self._make_serializable(data)
        self._send_response(json.dumps(serializable_data, ensure_ascii=False), "application/json", status)

    def _make_serializable(self, obj):
        # Рекурсивно преобразует объект в сериализуемый формат
        if isinstance(obj, (str, int, float, bool, type(None))):
            return obj
        elif isinstance(obj, (list, tuple)):
            return [self._make_serializable(item) for item in obj]
        elif isinstance(obj, dict):
            return {key: self._make_serializable(value) for key, value in obj.items()}
        elif hasattr(obj, '__dict__'):
            # Для объектов - используем их __dict__
            return self._make_serializable(obj.__dict__)
        elif hasattr(obj, 'to_dict'):
            # Если у объекта есть метод to_dict, используем его
            return obj.to_dict()
        else:
            # Для остальных типов возвращаем строковое представление
            return str(obj)

    def _redirect(self, location):
        self.send_response(302)
        self.send_header("Location", location)
        self.end_headers()

    def _serve_static_file(self, path):
        # Обслуживает статические файлы (CSS, JS, изображения)
        try:
            # Убираем /static/ из пути
            file_path = path[8:]

            # Определяем Content-Type по расширению файла
            content_type = "text/plain"
            if path.endswith(".css"):
                content_type = "text/css"
            elif path.endswith(".js"):
                content_type = "application/javascript"
            elif path.endswith(".png"):
                content_type = "image/png"
            elif path.endswith(".jpg") or path.endswith(".jpeg"):
                content_type = "image/jpeg"

            # Пытаемся прочитать файл
            full_path = os.path.join("static", file_path)
            if os.path.exists(full_path) and os.path.isfile(full_path):
                with open(full_path, "rb") as f:
                    content = f.read()

                self.send_response(200)
                self.send_header("Content-type", content_type)
                self.end_headers()
                self.wfile.write(content)
            else:
                self._send_html("Файл не найден", 404)

        except Exception as e:
            self._send_html(f"Ошибка при загрузке файла: {str(e)}", 500)

    def _prepare_match_data(self, state, match_dto):
        # Подготавливает данные матча для шаблона с защитой от None
        print(f"🔍 Подготовка данных матча. State: {state}")  # ДЕБАГ

        # Защита от None
        if not isinstance(state, dict):
            state = {}
            print("⚠️ State не является словарем, создаем пустой")

        # Получаем имена игроков
        player1 = self.player_dao.get_by_id(match_dto.player1_id)
        player2 = self.player_dao.get_by_id(match_dto.player2_id)

        player1_name = player1.name if player1 else f"Игрок {match_dto.player1_id}"
        player2_name = player2.name if player2 else f"Игрок {match_dto.player2_id}"

        # Безопасное извлечение данных из state
        sets_score = state.get('sets_score') or {'player_1': 0, 'player_2': 0}
        current_set = state.get('current_set') or {}
        games_score = current_set.get('games_score') or {'player_1': 0, 'player_2': 0}
        current_game = current_set.get('current_game') or {'player_1_score': 0, 'player_2_score': 0}

        print(f"🔍 Текущая игра: {current_game}")  # ДЕБАГ

        # Безопасное получение очков
        if isinstance(current_game, dict):
            p1_points = current_game.get('player_1_score', 0)
            p2_points = current_game.get('player_2_score', 0)
        else:
            p1_points = 0
            p2_points = 0
            print("⚠️ current_game не является словарем")

        tie_break_mode = current_set.get('tie_break_mode', False)

        # Форматируем очки для отображения
        p1_point_display = self._format_tennis_point(p1_points, tie_break_mode)
        p2_point_display = self._format_tennis_point(p2_points, tie_break_mode)

        # Определяем лидера в текущем гейме
        player1_leading = p1_points > p2_points
        player2_leading = p2_points > p1_points

        # Подготавливаем завершенные сеты
        completed_sets = []
        raw_completed_sets = state.get('completed_sets', [])

        for i, completed_set in enumerate(raw_completed_sets):
            if completed_set and isinstance(completed_set, dict):
                set_games = completed_set.get('games_score', {})
                completed_sets.append({
                    'set_number': i + 1,
                    'player1_games': set_games.get('player_1', 0),
                    'player2_games': set_games.get('player_2', 0)
                })

        # Определяем победителя
        winner_name = ""
        is_match_finished = state.get('is_match_finished', False)
        match_winner = state.get('match_winner')

        if is_match_finished and match_winner:
            winner_name = player1_name if match_winner == 'player_1' else player2_name

        result = {
            'player1_name': player1_name,
            'player2_name': player2_name,
            'player1_sets': sets_score.get('player_1', 0),
            'player2_sets': sets_score.get('player_2', 0),
            'player1_games': games_score.get('player_1', 0),
            'player2_games': games_score.get('player_2', 0),
            'player1_points': p1_point_display,
            'player2_points': p2_point_display,
            'player1_leading': player1_leading,
            'player2_leading': player2_leading,
            'is_match_finished': is_match_finished,
            'match_winner': match_winner,
            'winner_name': winner_name,
            'tie_break_mode': tie_break_mode,
            'completed_sets': completed_sets
        }

        print(f"🔍 Подготовленные данные: {result}")  # ДЕБАГ
        return result

    def _format_tennis_point(self, score, is_tie_break=False):
        # Форматирует числовые очки в теннисный формат
        if is_tie_break:
            return str(score)

        points_map = {0: '0', 1: '15', 2: '30', 3: '40'}
        if score <= 3:
            return points_map.get(score, str(score))
        elif score == 4:
            return '40'  # Обычное 40
        else:
            return 'AD'  # Advantage

    def _prepare_finished_matches_data(self, finished_matches):
        # Подготавливает данные завершенных матчей для таблицы
        matches_data = []

        for match in finished_matches:
            # Получаем информацию об игроках
            player1 = self.player_dao.get_by_id(match.player1_id)
            player2 = self.player_dao.get_by_id(match.player2_id)
            winner = self.player_dao.get_by_id(match.winner_id) if match.winner_id else None

            player1_name = player1.name if player1 else f"Игрок {match.player1_id}"
            player2_name = player2.name if player2 else f"Игрок {match.player2_id}"
            winner_name = winner.name if winner else "Не определен"

            matches_data.append({
                'id': match.id,
                'player1_name': player1_name,
                'player2_name': player2_name,
                'winner_name': winner_name
            })

        return matches_data

    def _get_match_state_from_dto(self, match_dto):
        # Получает состояние матча из DTO объекта
        if match_dto is None:
            return {}
        # Если у match_dto есть атрибут score, используем его
        if hasattr(match_dto, 'score') and match_dto.score:
            return self._make_serializable(match_dto.score) or {}

        # Иначе создаем базовое состояние
        return {
            'best_of': 3,
            'sets_score': {'player_1': 0, 'player_2': 0},
            'is_match_finished': True,
            'match_winner': 'player_1' if getattr(match_dto, 'winner_id', None) == match_dto.player1_id else 'player_2'
        }

    def _render_template(self, template_name, context=None):
        """
        Рендерит HTML-шаблон с использованием Jinja2.

        :param template_name: Имя файла шаблона (например, "match_score.html")
        :param context: Словарь данных для подстановки в шаблон
        :return: Сформированный HTML-код в виде строки
        """
        if context is None:
            context = {}

        try:
            # Загружаем шаблон из каталога templates/
            template = env.get_template(template_name)

            # Рендерим HTML с подстановкой переменных
            rendered_html = template.render(**context)

            return rendered_html

        except Exception as e:
            # Возвращаем читаемое сообщение об ошибке, если что-то пошло не так
            return f"<h3>Ошибка при рендеринге шаблона '{template_name}': {str(e)}</h3>"

    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        query_params = parse_qs(parsed_path.query)

        # Обслуживаем статические файлы
        if path.startswith("/static/"):
            self._serve_static_file(path)
            return

        try:
            if path == "/":
                # Главная страница
                html = self._render_template("index.html")
                self._send_html(html)

            elif path == "/new-match":
                # Страница создания нового матча - передаем список игроков
                players = self.player_handler.get_all_players()
                html = self._render_template("new_match.html", {"players": players})
                self._send_html(html)

            elif path.startswith("/match/"):
                # Страница матча
                try:
                    match_id = int(path.split("/")[-1])
                    print(f"🔍 Загрузка матча ID: {match_id}")
                except ValueError:
                    self._send_html("Неверный ID матча", 400)
                    return

                # Получаем информацию о матче
                match_dto = self.match_handler.get_match(match_id)
                if not match_dto:
                    self._send_html("Матч не найден", 404)
                    return

                # Получаем текущее состояние матча
                match_service = self.ongoing_match.get_match_service(match_id)
                if match_service:
                    try:
                        state = match_service.get_match_state()
                        if not isinstance(state, dict):
                            print(f"⚠️ Состояние матча {match_id} не является словарем: {state}")
                            state = {}
                    except Exception as e:
                        print(f"❌ Ошибка при получении состояния матча {match_id}: {e}")
                        state = {}
                else:
                    # Если матч не в активных, загружаем состояние из БД
                    state = self._get_match_state_from_dto(match_dto)
                    print(f"📁 Матч {match_id} загружен из БД, состояние: {state}")

                # Гарантируем, что state - словарь
                if not isinstance(state, dict):
                    state = {}

                # Подготавливаем данные для шаблона
                match_data = self._prepare_match_data(state, match_dto)
                match_data["match_id"] = match_dto.id

                # Рендерим таблицу матча
                match_table = self._render_template("match_table.html", match_data)

                # Рендерим основную страницу матча
                html = self._render_template("match_score.html", {
                    "match_id": match_dto.id,
                    "player1_name": match_data['player1_name'],
                    "player2_name": match_data['player2_name'],
                    "match_table": match_table,
                    "is_match_finished": match_data['is_match_finished'],
                    "winner_name": match_data['winner_name']
                })
                self._send_html(html)

            elif path == "/matches":
                # Страница завершенных матчей
                finished_matches = self.match_dao.get_finished_matches()

                # Применяем фильтр по имени игрока, если указан
                player_name_filter = query_params.get('player_name', [None])[0]
                if player_name_filter:
                    filtered_matches = []
                    for match in finished_matches:
                        player1 = self.player_dao.get_by_id(match.player1_id)
                        player2 = self.player_dao.get_by_id(match.player2_id)
                        winner = self.player_dao.get_by_id(match.winner_id) if match.winner_id else None

                        # Проверяем совпадение имени в любом из игроков
                        if (player1 and player_name_filter.lower() in player1.name.lower()) or \
                                (player2 and player_name_filter.lower() in player2.name.lower()) or \
                                (winner and player_name_filter.lower() in winner.name.lower()):
                            filtered_matches.append(match)
                    finished_matches = filtered_matches

                # Подготавливаем данные для таблицы
                matches_data = self._prepare_finished_matches_data(finished_matches)

                # Рендерим таблицу завершенных матчей
                matches_table = self._render_template("finished_matches_table.html", {
                    "matches": matches_data,
                    "player_name_filter": player_name_filter or ""
                })

                # Рендерим основную страницу
                html = self._render_template("matches.html", {
                    "matches_table": matches_table
                })
                self._send_html(html)

            elif path == "/players":
                # Страница списка игроков
                players = self.player_handler.get_all_players()
                html = self._render_template("players.html", {"players": players})
                self._send_html(html)

            else:
                # Страница не найдена
                self._send_html("Страница не найдена", 404)

        except Exception as e:
            print(f"💥 Критическая ошибка в do_GET: {e}")
            import traceback
            traceback.print_exc()
            self._send_html(f"Внутренняя ошибка сервера: {str(e)}", 500)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length).decode()
        data = parse_qs(body)

        try:
            # === ДОБАВЛЕНИЕ ОЧКА ===
            if path.startswith("/match/"):
                try:
                    match_id = int(path.split("/")[-1])
                except:
                    self._send_html("Неверный ID", 400)
                    return

                winner = data.get("winner", [None])[0]
                print(f"🎾 Добавление очка: match_id={match_id}, winner={winner}")  # ДЕБАГ

                if winner not in ["player1", "player2"]:
                    self._send_html("Неверный игрок", 400)
                    return

                player_key = "player_1" if winner == "player1" else "player_2"

                try:
                    is_finished = self.match_handler.add_point(match_id, player_key)
                    print(f"✅ Очко добавлено. Матч завершен: {is_finished}")  # ДЕБАГ
                except Exception as e:
                    print(f"❌ Ошибка при добавлении очка: {e}")  # ДЕБАГ
                    raise

                if is_finished:
                    self._redirect("/matches")
                else:
                    self._redirect(f"/match/{match_id}")
                return

            # === СОЗДАНИЕ МАТЧА ===
            if path == "/new-match":
                p1 = data.get("player1_id", [""])[0]
                p2 = data.get("player2_id", [""])[0]
                try:
                    p1_id, p2_id = int(p1), int(p2)
                    if p1_id == p2_id:
                        raise ValueError("Игроки одинаковые")
                except:
                    self._send_html("Неверные ID игроков", 400)
                    return

                match = self.match_handler.create_match(p1_id, p2_id)
                self._redirect(f"/match/{match.id}")
                return

        except Exception as e:
            self._send_html(f"Ошибка: {e}", 500)



def main():
    PORT = 8080
    print(f"🚀 Сервер запущен на http://localhost:{PORT}")
    print("📊 Доступные пути:")
    print("   / - Главная страница")
    print("   /new-match - Создание нового матча")
    print("   /match/{id} - Просмотр матча")
    print("   /matches - Завершенные матчи")
    print("   /players - Список игроков")

    with HTTPServer(("0.0.0.0", PORT), TennisHTTPRequestHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Сервер остановлен")


if __name__ == "__main__":
    main()