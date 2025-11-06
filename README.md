# 🧱 Autonomous Wall Finishing Control System

An intelligent coverage path planning and visualization system for an autonomous wall-finishing robot, built using FastAPI for the backend and a canvas-based interactive frontend.

This system plans and visualizes zig-zag coverage trajectories over rectangular wall areas while avoiding multiple rectangular obstacles. It supports customizable parameters like step size and robot footprint inflation, ensuring safe and efficient wall coverage.

# 🚀 Features
# 🧩 Coverage Planning

Zig-zag coverage path planning for rectangular walls.

Support for multiple rectangular obstacles.

Adjustable step size and obstacle inflation (robot footprint).

Path compression for efficient movement and reduced redundant motions.

# ⚙️ Backend (FastAPI)

Built using FastAPI with asynchronous architecture.

SQLite database for trajectory storage with:

WAL (Write-Ahead Logging) mode.

Query indexing and optimized performance.

Metadata: number of points, timestamps, etc.

Async in-process message broker for live updates and event notifications.

API endpoints for planning, saving, and retrieving coverage trajectories.

# 💡 Frontend

Simple static web interface served via FastAPI.

Interactive canvas-based visualization — no Matplotlib required.

Tools for:

Drawing wall and obstacle regions.

Generating and visualizing paths.

Animated trajectory playback.

On-screen explanation overlay for clarity.

# 🧪 Testing

Automated tests for:

Planning logic and obstacle handling.

Database operations (save/retrieve).

API endpoints and response performance.

⚡ Quick Start (Windows PowerShell)
1️⃣ Create and activate a virtual environment:

python -m venv .venv
.\.venv\Scripts\Activate.ps1

2️⃣ Install dependencies:

pip install -r requirements.txt

3️⃣ Run the application:

uvicorn main:app --reload

4️⃣ Open the frontend:

Visit either:

http://127.0.0.1:8000

or open static/index.html directly via
http://127.0.0.1:8000/static/index.html

# 🧠 Usage

Draw or define the wall boundary and any obstacles.

Adjust the step size and robot footprint (inflation).

Click Generate Path to compute the optimal zig-zag trajectory.

Visualize the path and use playback controls to animate robot movement.

Optionally save or retrieve trajectories from the database.

# 🧰 Run Tests

pytest -q

# 🗃️ Database Details

Engine: SQLite

Optimizations:

WAL mode for concurrent reads/writes.

Caching and indexing for faster retrieval.

Stored Data:

Trajectory ID

Wall and obstacle geometry

Number of points

Timestamp

For production environments, consider upgrading to PostgreSQL with:

Connection pooling (e.g., via asyncpg)

Background workers for heavy planning tasks

External message brokers (e.g., Redis or RabbitMQ)
