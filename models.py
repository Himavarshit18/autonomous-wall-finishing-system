from sqlalchemy import Column, Integer, Float, String, Index, DateTime
from sqlalchemy.sql import func
from database import Base


class Trajectory(Base):
    __tablename__ = "trajectories"

    id = Column(Integer, primary_key=True, index=True)
    wall_width = Column(Float, nullable=False, index=True)
    wall_height = Column(Float, nullable=False, index=True)
    trajectory_data = Column(String, nullable=False)
    num_points = Column(Integer, nullable=False, default=0, index=True)
    trajectory_hash = Column(String(64), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)


# Composite index for dimension queries
Index("idx_wall_dimensions", Trajectory.wall_width, Trajectory.wall_height)
