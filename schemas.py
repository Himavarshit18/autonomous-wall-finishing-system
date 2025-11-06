from pydantic import BaseModel, Field
from typing import List, Tuple, Optional


class WallInput(BaseModel):
    width: float
    height: float
    obstacles: Optional[List[Tuple[float, float, float, float]]] = Field(default_factory=list)
    step: Optional[float] = 10.0
    inflation: Optional[float] = 0.0


class TrajectoryBase(BaseModel):
    wall_width: float
    wall_height: float
    trajectory_data: str
    num_points: int


class TrajectoryCreate(TrajectoryBase):
    pass


class TrajectoryOut(TrajectoryBase):
    id: int

    model_config = {
        "from_attributes": True
    }
