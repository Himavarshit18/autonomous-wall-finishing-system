from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from database import SessionLocal
from models import Trajectory
from schemas import WallInput, TrajectoryOut
from coverage_planner import generate_coverage_path
from message_broker import publish
import json
import hashlib
from datetime import datetime


router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _hash_trajectory(serialized: str) -> str:
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


@router.post("/plan", response_model=TrajectoryOut)
async def create_plan(wall: WallInput, db: Session = Depends(get_db)):
    # Use all parameters from WallInput for planning
    path = generate_coverage_path(
        wall.width,
        wall.height,
        wall.obstacles,
        step=wall.step if hasattr(wall, 'step') and wall.step is not None else 10.0,
        inflation=wall.inflation if hasattr(wall, 'inflation') and wall.inflation is not None else 0.0,
        compress=True
    )
    serialized = json.dumps(path)
    traj = Trajectory(
        wall_width=wall.width,
        wall_height=wall.height,
        trajectory_data=serialized,
        num_points=len(path),
        trajectory_hash=_hash_trajectory(serialized),
    )
    db.add(traj)
    db.commit()
    db.refresh(traj)

    # publish notification to subscribers
    try:
        await publish({"event": "new_trajectory", "id": traj.id})
    except Exception:
        # best-effort publish
        pass

    return traj


@router.get("/trajectories", response_model=list[TrajectoryOut])
def get_all_trajectories(db: Session = Depends(get_db)):
    return db.query(Trajectory).order_by(Trajectory.created_at.desc()).limit(100).all()


@router.get("/trajectory/{trajectory_id}", response_model=TrajectoryOut)
def get_one_trajectory(trajectory_id: int, db: Session = Depends(get_db)):
    traj = db.query(Trajectory).filter(Trajectory.id == trajectory_id).first()
    if not traj:
        raise HTTPException(status_code=404, detail="Trajectory not found")
    return traj


@router.get("/search", response_model=list[TrajectoryOut])
def search_trajectories(min_points: int = Query(0, ge=0), start: str | None = None, end: str | None = None, db: Session = Depends(get_db)):
    """Basic search: filter by minimum number of points and optional created_at range (ISO)"""
    q = db.query(Trajectory).filter(Trajectory.num_points >= min_points)
    if start:
        try:
            sdt = datetime.fromisoformat(start)
            q = q.filter(Trajectory.created_at >= sdt)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid start datetime format")
    if end:
        try:
            edt = datetime.fromisoformat(end)
            q = q.filter(Trajectory.created_at <= edt)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid end datetime format")
    return q.order_by(Trajectory.created_at.desc()).limit(200).all()
