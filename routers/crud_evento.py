from fastapi import APIRouter, HTTPException
from db import get_connection
from models import Evento
from typing import List

router = APIRouter()


@router.get("/eventos", response_model=List[Evento])
async def listar_eventos():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_evento, nome, descricao, data_evento, carga_horaria, publico_estimado, id_espaco FROM evento")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [Evento(id_evento=r[0], nome=r[1], descricao=r[2], data_evento=r[3], carga_horaria=r[4], publico_estimado=r[5], id_espaco=r[6]) for r in rows]


@router.get("/evento/{id_evento}", response_model=Evento)
async def get_evento(id_evento: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_evento, nome, descricao, data_evento, carga_horaria, publico_estimado, id_espaco FROM evento WHERE id_evento=%s", (id_evento,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return Evento(id_evento=row[0], nome=row[1], descricao=row[2], data_evento=row[3], carga_horaria=row[4], publico_estimado=row[5], id_espaco=row[6])
    raise HTTPException(404, "Evento não encontrado")


@router.post("/evento")
async def criar_evento(eve: Evento):
    conn = get_connection()
    cur = conn.cursor()
    if eve.id_evento is not None:
        cur.execute("SELECT id_evento FROM evento WHERE id_evento=%s", (eve.id_evento,))
        if cur.fetchone():
            cur.close()
            conn.close()
            raise HTTPException(400, "Evento já existe")
    try:
        if eve.id_evento is not None:
            cur.execute(
                "INSERT INTO evento (id_evento, nome, descricao, data_evento, carga_horaria, publico_estimado, id_espaco) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (eve.id_evento, eve.nome, eve.descricao, eve.data_evento, eve.carga_horaria, eve.publico_estimado, eve.id_espaco)
            )
        else:
            cur.execute(
                "INSERT INTO evento (nome, descricao, data_evento, carga_horaria, publico_estimado, id_espaco) VALUES (%s, %s, %s, %s, %s, %s)",
                (eve.nome, eve.descricao, eve.data_evento, eve.carga_horaria, eve.publico_estimado, eve.id_espaco)
            )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao criar evento: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Evento criado com sucesso"}


@router.put("/evento/{id_evento}")
async def atualizar_evento(id_evento: int, eve: Evento):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_evento FROM evento WHERE id_evento=%s", (id_evento,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Evento não encontrado")
    try:
        cur.execute(
            "UPDATE evento SET nome=%s, descricao=%s, data_evento=%s, carga_horaria=%s, publico_estimado=%s, id_espaco=%s WHERE id_evento=%s",
            (eve.nome, eve.descricao, eve.data_evento, eve.carga_horaria, eve.publico_estimado, eve.id_espaco, id_evento)
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao atualizar: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Evento atualizado"}


@router.delete("/evento/{id_evento}")
async def deletar_evento(id_evento: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_evento FROM evento WHERE id_evento=%s", (id_evento,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Evento não encontrado")
    try:
        cur.execute("DELETE FROM evento WHERE id_evento=%s", (id_evento,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao remover: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Evento removido"}
