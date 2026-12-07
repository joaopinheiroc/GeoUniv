from fastapi import APIRouter, HTTPException
from db import get_connection
from models import Espaco
from typing import List

router = APIRouter()


@router.get("/espacos", response_model=List[Espaco])
async def listar_espacos():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_espaco, numero, nome, capacidade, tipo, id_bloco FROM espaco")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [Espaco(id_espaco=r[0], numero=r[1], nome=r[2], capacidade=r[3], tipo=r[4], id_bloco=r[5]) for r in rows]


@router.get("/espaco/{id_espaco}", response_model=Espaco)
async def get_espaco(id_espaco: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_espaco, numero, nome, capacidade, tipo, id_bloco FROM espaco WHERE id_espaco=%s", (id_espaco,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return Espaco(id_espaco=row[0], numero=row[1], nome=row[2], capacidade=row[3], tipo=row[4], id_bloco=row[5])
    raise HTTPException(404, "Espaço não encontrado")


@router.post("/espaco")
async def criar_espaco(esp: Espaco):
    conn = get_connection()
    cur = conn.cursor()
    if esp.id_espaco is not None:
        cur.execute("SELECT id_espaco FROM espaco WHERE id_espaco=%s", (esp.id_espaco,))
        if cur.fetchone():
            cur.close()
            conn.close()
            raise HTTPException(400, "Espaço já existe")
    try:
        if esp.id_espaco is not None:
            cur.execute(
                "INSERT INTO espaco (id_espaco, numero, nome, capacidade, tipo, id_bloco) VALUES (%s, %s, %s, %s, %s, %s)",
                (esp.id_espaco, esp.numero, esp.nome, esp.capacidade, esp.tipo, esp.id_bloco)
            )
        else:
            cur.execute(
                "INSERT INTO espaco (numero, nome, capacidade, tipo, id_bloco) VALUES (%s, %s, %s, %s, %s)",
                (esp.numero, esp.nome, esp.capacidade, esp.tipo, esp.id_bloco)
            )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao criar espaço: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Espaço criado com sucesso"}


@router.put("/espaco/{id_espaco}")
async def atualizar_espaco(id_espaco: int, esp: Espaco):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_espaco FROM espaco WHERE id_espaco=%s", (id_espaco,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Espaço não encontrado")
    try:
        cur.execute(
            "UPDATE espaco SET numero=%s, nome=%s, capacidade=%s, tipo=%s, id_bloco=%s WHERE id_espaco=%s",
            (esp.numero, esp.nome, esp.capacidade, esp.tipo, esp.id_bloco, id_espaco)
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao atualizar: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Espaço atualizado"}


@router.delete("/espaco/{id_espaco}")
async def deletar_espaco(id_espaco: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_espaco FROM espaco WHERE id_espaco=%s", (id_espaco,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Espaço não encontrado")
    try:
        cur.execute("DELETE FROM espaco WHERE id_espaco=%s", (id_espaco,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao remover: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Espaço removido"}
