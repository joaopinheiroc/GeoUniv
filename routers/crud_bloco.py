from fastapi import APIRouter, HTTPException
from db import get_connection
from models import Bloco
from typing import List

router = APIRouter()


@router.get("/blocos", response_model=List[Bloco])
async def listar_blocos():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_bloco, nome, sigla, id_campus FROM bloco")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [Bloco(id_bloco=r[0], nome=r[1], sigla=r[2], id_campus=r[3]) for r in rows]


@router.get("/bloco/{id_bloco}", response_model=Bloco)
async def get_bloco(id_bloco: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_bloco, nome, sigla, id_campus FROM bloco WHERE id_bloco=%s", (id_bloco,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return Bloco(id_bloco=row[0], nome=row[1], sigla=row[2], id_campus=row[3])
    raise HTTPException(404, "Bloco não encontrado")


@router.post("/bloco")
async def criar_bloco(blo: Bloco):
    conn = get_connection()
    cur = conn.cursor()
    if blo.id_bloco is not None:
        cur.execute("SELECT id_bloco FROM bloco WHERE id_bloco=%s", (blo.id_bloco,))
        if cur.fetchone():
            cur.close()
            conn.close()
            raise HTTPException(400, "Bloco já existe")
    try:
        if blo.id_bloco is not None:
            cur.execute(
                "INSERT INTO bloco (id_bloco, nome, sigla, id_campus) VALUES (%s, %s, %s, %s)",
                (blo.id_bloco, blo.nome, blo.sigla, blo.id_campus)
            )
        else:
            cur.execute(
                "INSERT INTO bloco (nome, sigla, id_campus) VALUES (%s, %s, %s)",
                (blo.nome, blo.sigla, blo.id_campus)
            )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao criar bloco: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Bloco criado com sucesso"}


@router.put("/bloco/{id_bloco}")
async def atualizar_bloco(id_bloco: int, blo: Bloco):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_bloco FROM bloco WHERE id_bloco=%s", (id_bloco,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Bloco não encontrado")
    try:
        cur.execute(
            "UPDATE bloco SET nome=%s, sigla=%s, id_campus=%s WHERE id_bloco=%s",
            (blo.nome, blo.sigla, blo.id_campus, id_bloco)
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao atualizar: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Bloco atualizado"}


@router.delete("/bloco/{id_bloco}")
async def deletar_bloco(id_bloco: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_bloco FROM bloco WHERE id_bloco=%s", (id_bloco,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Bloco não encontrado")
    try:
        cur.execute("DELETE FROM bloco WHERE id_bloco=%s", (id_bloco,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao remover: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Bloco removido"}
