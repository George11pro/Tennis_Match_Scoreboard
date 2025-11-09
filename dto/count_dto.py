from pydantic import BaseModel

class CountDTO(BaseModel):
    player1_score: int
    player2_score: int
