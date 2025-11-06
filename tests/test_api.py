from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_plan_and_retrieve():
    wall = {"width": 100, "height": 100, "obstacles": [[30, 30, 20, 20]]}
    # measure response time
    import time
    start = time.time()
    res = client.post("/plan", json=wall)
    elapsed = (time.time() - start) * 1000
    assert res.status_code == 200
    assert elapsed < 2000  # should be reasonably fast
    data = res.json()
    assert "trajectory_data" in data
    assert "num_points" in data and data["num_points"] > 0

    traj_id = data["id"]

    # retrieve by id
    one = client.get(f"/trajectory/{traj_id}")
    assert one.status_code == 200

    # search by min_points
    search = client.get("/search?min_points=1")
    assert search.status_code == 200
    assert isinstance(search.json(), list)
