from fastapi import FastAPI

from routers.crud_campus import router as campus_router
from routers.crud_bloco import router as bloco_router
from routers.crud_espaco import router as espaco_router
from routers.crud_departamento import router as departamento_router
from routers.crud_usuario import router as usuario_router
from routers.crud_reserva import router as reserva_router
from routers.crud_ocorrencia import router as ocorrencia_router
from routers.crud_evento import router as evento_router
from routers.crud_equipamento import router as equipamento_router
from routers.crud_manutencao import router as manutencao_router

app = FastAPI(
    title="API GeoUniv",
    version="1.0"
)

app.include_router(campus_router, tags=["Campus"])
app.include_router(bloco_router, tags=["Blocos"])
app.include_router(espaco_router, tags=["Espaços"])
app.include_router(departamento_router, tags=["Departamentos"])
app.include_router(usuario_router, tags=["Usuários"])
app.include_router(reserva_router, tags=["Reservas"])
app.include_router(ocorrencia_router, tags=["Ocorrências"])
app.include_router(evento_router, tags=["Eventos"])
app.include_router(equipamento_router, tags=["Equipamentos"])
app.include_router(manutencao_router, tags=["Manutenções"])
