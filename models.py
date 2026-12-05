from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class Campus(BaseModel):
    id_campus: Optional[int] = None
    nome: str
    endereco: str

class Bloco(BaseModel):
    id_bloco: Optional[int] = None
    nome: str
    sigla: str
    id_campus: int

class Espaco(BaseModel):
    id_espaco: Optional[int] = None
    numero: str
    nome: str
    capacidade: int
    tipo: str
    id_bloco: int

class Departamento(BaseModel):
    id_depto: Optional[int] = None
    nome: str
    centro_academico: str
    id_chefe: Optional[int] = None

class DepartamentoUpdate(BaseModel):
    nome: Optional[str] = None
    centro_academico: Optional[str] = None
    id_chefe: Optional[int] = None

class Usuario(BaseModel):
    id_usuario: Optional[int] = None
    matricula: str
    nome: str
    email: str
    id_depto: int

class UsuarioUpdate(BaseModel):
    matricula: Optional[str] = None
    nome: Optional[str] = None
    email: Optional[str] = None
    id_depto: Optional[int] = None

class Reserva(BaseModel):
    id_reserva: Optional[int] = None
    data_hora_inicio: datetime
    data_hora_fim: datetime
    status: str = "Pendente"
    id_usuario: int
    id_espaco: int

class ReservaUpdate(BaseModel):
    data_hora_inicio: Optional[datetime] = None
    data_hora_fim: Optional[datetime] = None
    status: Optional[str] = None
    id_usuario: Optional[int] = None
    id_espaco: Optional[int] = None

class Ocorrencia(BaseModel):
    id_ocorrencia: Optional[int] = None
    descricao_problema: str
    data_registro: datetime
    status_resolucao: str = "Aberta"
    id_usuario: int
    id_espaco: int

class OcorrenciaUpdate(BaseModel):
    descricao_problema: Optional[str] = None
    data_registro: Optional[datetime] = None
    status_resolucao: Optional[str] = None
    id_usuario: Optional[int] = None
    id_espaco: Optional[int] = None

class Evento(BaseModel):
    id_evento: Optional[int] = None
    nome: str
    descricao: Optional[str] = None
    data_evento: date
    carga_horaria: int
    publico_estimado: int
    id_espaco: int

class Equipamento(BaseModel):
    id_equipamento: Optional[int] = None
    num_patrimonio: str
    nome: str
    estado_conservacao: str
    id_espaco: int

class EquipamentoUpdate(BaseModel):
    num_patrimonio: Optional[str] = None
    nome: Optional[str] = None
    estado_conservacao: Optional[str] = None
    id_espaco: Optional[int] = None

class Manutencao(BaseModel):
    id_manutencao: Optional[int] = None
    tipo_manutencao: str
    data_execucao: date
    custo_estimado: float
    id_espaco: int
