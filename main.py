from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from database import Base, engine
from routes import router
from logger import log_requests

# Recreate DB schema
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Autonomous Wall Finishing Control System")

# Middleware
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)
app.middleware("http")(log_requests)

# Include routes
app.include_router(router)

# Static frontend
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def root():
    return {"message": "Wall Finishing Robot Backend Active"}
