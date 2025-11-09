# tests.py

import pytest
from db.database import init_db, SessionLocal
from dao.player_dao import PlayerDAO
from dao.match_dao import MatchDAO
from service.players_service import PlayersService
from ungoingmatch.ungoing_match import UngoingMatch
from controller.player_handler import PlayerHandler
from controller.match_handler import MatchHandler
from controller.score_handler import ScoreHandler

@pytest.fixture
def setup_app():
    init_db()
    db = SessionLocal()
    player_dao = PlayerDAO(db)
    match_dao = MatchDAO(db)
    player_svc = PlayersService(player_dao)
    ongoing = UngoingMatch()
    ph = PlayerHandler(player_dao, player_svc)
    mh = MatchHandler(match_dao, player_svc, ongoing)
    sh = ScoreHandler(ongoing)
    yield ph, mh, sh, db
    db.close()

def test_create_and_score(setup_app):
    ph, mh, sh, db = setup_app
    p1 = ph.create_player("A")
    p2 = ph.create_player("B")
    match = mh.create_match(p1.id, p2.id, best_of=1)
    for _ in range(4):
        mh.add_point(match.id, p1.id)
    state = sh.get_current_score()
    assert state["is_match_finished"] is True
    assert state["match_winner"] == "player_1"
