from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import crud, schemas
from .database import Base, engine, get_db


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Linux Server Monitor API",
    description="Central API for collecting and reading Linux server metrics.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/metrics", response_model=schemas.MetricRead)
def create_metric(payload: schemas.MetricCreate, db: Session = Depends(get_db)):
    return crud.save_metric(db, payload)


@app.get("/api/servers", response_model=list[schemas.ServerRead])
def list_servers(db: Session = Depends(get_db)):
    return crud.list_servers(db)


@app.get("/api/servers/{server_id}/latest", response_model=schemas.MetricRead)
def latest_metric(server_id: int, db: Session = Depends(get_db)):
    metric = crud.get_latest_metric(db, server_id)
    if metric is None:
        raise HTTPException(status_code=404, detail="No metrics found for server.")
    return metric


@app.get("/api/servers/{server_id}/metrics", response_model=list[schemas.MetricRead])
def metric_history(server_id: int, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_metrics(db, server_id, limit)
