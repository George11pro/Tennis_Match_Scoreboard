from ungoingmatch.ungoing_match import UngoingMatch


class ScoreHandler:
    def __init__(self, ungoing: UngoingMatch):
        self.ungoing = ungoing

    def get_current_score(self):
        mm = self.ungoing.get_manager()
        return mm.get_match_state()
