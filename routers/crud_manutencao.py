from fastapi import APIRouter, HTTPException
from db import get_connection
from models import Manutencao
from typing import List

router = APIRouter()


@router.get("/manutencoes", response_model=List[Manutencao])
async def listar_manutencoes():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_manutencao, tipo_manutencao, data_execucao, custo_estimado, id_espaco FROM manutencao")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [Manutencao(id_manutencao=r[0], tipo_manutencao=r[1], data_execucao=r[2], custo_estimado=r[3], id_espaco=r[4]) for r in rows]


@router.get("/manutencao/{id_manutencao}", response_model=Manutencao)
async def get_manutencao(id_manutencao: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_manutencao, tipo_manutencao, data_execucao, custo_estimado, id_espaco FROM manutencao WHERE id_manutencao=%s", (id_manutencao,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return Manutencao(id_manutencao=row[0], tipo_manutencao=row[1], data_execucao=row[2], custo_estimado=row[3], id_espaco=row[4])
    raise HTTPException(404, "Manutenção não encontrada")


@router.post("/manutencao")
async def criar_manutencao(man: Manutencao):
    conn = get_connection()
    cur = conn.cursor()
    if man.id_manutencao is not None:
        cur.execute("SELECT id_manutencao FROM manutencao WHERE id_manutencao=%s", (man.id_manutencao,))
        if cur.fetchone():
            cur.close()
            conn.close()
            raise HTTPException(400, "Manutenção já existe")
    try:
        if man.id_manutencao is not None:
            cur.execute(
                "INSERT INTO manutencao (id_manutencao, tipo_manutencao, data_execucao, custo_estimado, id_espaco) VALUES (%s, %s, %s, %s, %s)",
                (man.id_manutencao, man.tipo_manutencao, man.data_execucao, man.custo_estimado, man.id_espaco)
            )
        else:
            cur.execute(
                "INSERT INTO manutencao (tipo_manutencao, data_execucao, custo_estimado, id_espaco) VALUES (%s, %s, %s, %s)",
                (man.tipo_manutencao, man.data_execucao, man.custo_estimado, man.id_espaco)
            )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao criar manutenção: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Manutenção criada com sucesso"}


@router.put("/manutencao/{id_manutencao}")
async def atualizar_manutencao(id_manutencao: int, man: Manutencao):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_manutencao FROM manutencao WHERE id_manutencao=%s", (id_manutencao,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Manutenção não encontrada")
    try:
        cur.execute(
            "UPDATE manutencao SET tipo_manutencao=%s, data_execucao=%s, custo_estimado=%s, id_espaco=%s WHERE id_manutencao=%s",
            (man.tipo_manutencao, man.data_execucao, man.custo_estimado, man.id_espaco, id_manutencao)
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao atualizar: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Manutenção atualizada"}


@router.delete("/manutencao/{id_manutencao}")
async def deletar_manutencao(id_manutencao: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_manutencao FROM manutencao WHERE id_manutencao=%s", (id_manutencao,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Manutenção não encontrada")
    try:
        cur.execute("DELETE FROM manutencao WHERE id_manutencao=%s", (id_manutencao,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao remover: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Manutenção removida"}
