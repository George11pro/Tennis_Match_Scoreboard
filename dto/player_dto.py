from pydantic import BaseModel
from typing import Optional

class PlayerDTO(BaseModel):
    id: Optional[int] = None
    name: str

    @classmethod
    def from_orm(cls, orm_obj):
        return cls(id=orm_obj.id, name=orm_obj.name)

class PlayerCreateDTO(BaseModel):
    name: str  # id не нужен при создании игрока

class PlayerOutDTO(PlayerDTO):
    pass  # DTO для отдачи наружу (например, API)
