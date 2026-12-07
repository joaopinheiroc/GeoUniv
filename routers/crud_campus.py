from fastapi import APIRouter, HTTPException
from db import get_connection
from models import Campus
from typing import List

router = APIRouter()


@router.get("/campi", response_model=List[Campus])
async def listar_campi():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_campus, nome, endereco FROM campus")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [Campus(id_campus=r[0], nome=r[1], endereco=r[2]) for r in rows]


@router.get("/campus/{id_campus}", response_model=Campus)
async def get_campus(id_campus: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_campus, nome, endereco FROM campus WHERE id_campus=%s", (id_campus,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return Campus(id_campus=row[0], nome=row[1], endereco=row[2])
    raise HTTPException(404, "Campus não encontrado")


@router.post("/campus")
async def criar_campus(cam: Campus):
    conn = get_connection()
    cur = conn.cursor()
    if cam.id_campus is not None:
        cur.execute("SELECT id_campus FROM campus WHERE id_campus=%s", (cam.id_campus,))
        if cur.fetchone():
            cur.close()
            conn.close()
            raise HTTPException(400, "Campus já existe")
    try:
        if cam.id_campus is not None:
            cur.execute(
                "INSERT INTO campus (id_campus, nome, endereco) VALUES (%s, %s, %s)",
                (cam.id_campus, cam.nome, cam.endereco)
            )
        else:
            cur.execute(
                "INSERT INTO campus (nome, endereco) VALUES (%s, %s)",
                (cam.nome, cam.endereco)
            )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao criar campus: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Campus criado com sucesso"}


@router.put("/campus/{id_campus}")
async def atualizar_campus(id_campus: int, cam: Campus):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_campus FROM campus WHERE id_campus=%s", (id_campus,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Campus não encontrado")
    try:
        cur.execute(
            "UPDATE campus SET nome=%s, endereco=%s WHERE id_campus=%s",
            (cam.nome, cam.endereco, id_campus)
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao atualizar: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Campus atualizado"}


@router.delete("/campus/{id_campus}")
async def deletar_campus(id_campus: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_campus FROM campus WHERE id_campus=%s", (id_campus,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Campus não encontrado")
    try:
        cur.execute("DELETE FROM campus WHERE id_campus=%s", (id_campus,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao remover: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Campus removido"}
