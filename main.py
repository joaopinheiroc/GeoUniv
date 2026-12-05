from fastapi import FastAPI

from routers.crud_campus import router as campus_router
from routers.crud_bloco import router as bloco_router
from routers.crud_espaco import router as espaco_router

app = FastAPI(
    title="API GeoUniv",
    version="1.0"
)

app.include_router(campus_router, tags=["Campus"])
app.include_router(bloco_router, tags=["Blocos"])
app.include_router(espaco_router, tags=["Espaços"])
