from fastapi import APIRouter, HTTPException
from db import get_connection
from models import Ocorrencia, OcorrenciaUpdate
from typing import List

router = APIRouter()


@router.get("/ocorrencias", response_model=List[Ocorrencia])
async def listar_ocorrencias():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_ocorrencia, descricao_problema, data_registro, status_resolucao, id_usuario, id_espaco FROM ocorrencia")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [Ocorrencia(id_ocorrencia=r[0], descricao_problema=r[1], data_registro=r[2], status_resolucao=r[3], id_usuario=r[4], id_espaco=r[5]) for r in rows]


@router.get("/ocorrencia/{id_ocorrencia}", response_model=Ocorrencia)
async def get_ocorrencia(id_ocorrencia: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_ocorrencia, descricao_problema, data_registro, status_resolucao, id_usuario, id_espaco FROM ocorrencia WHERE id_ocorrencia=%s", (id_ocorrencia,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return Ocorrencia(id_ocorrencia=row[0], descricao_problema=row[1], data_registro=row[2], status_resolucao=row[3], id_usuario=row[4], id_espaco=row[5])
    raise HTTPException(404, "Ocorrência não encontrada")


@router.post("/ocorrencia")
async def criar_ocorrencia(oco: Ocorrencia):
    conn = get_connection()
    cur = conn.cursor()
    if oco.id_ocorrencia is not None:
        cur.execute("SELECT id_ocorrencia FROM ocorrencia WHERE id_ocorrencia=%s", (oco.id_ocorrencia,))
        if cur.fetchone():
            cur.close()
            conn.close()
            raise HTTPException(400, "Ocorrência já existe")
    try:
        if oco.id_ocorrencia is not None:
            cur.execute(
                "INSERT INTO ocorrencia (id_ocorrencia, descricao_problema, data_registro, status_resolucao, id_usuario, id_espaco) VALUES (%s, %s, %s, %s, %s, %s)",
                (oco.id_ocorrencia, oco.descricao_problema, oco.data_registro, oco.status_resolucao, oco.id_usuario, oco.id_espaco)
            )
        else:
            cur.execute(
                "INSERT INTO ocorrencia (descricao_problema, data_registro, status_resolucao, id_usuario, id_espaco) VALUES (%s, %s, %s, %s, %s)",
                (oco.descricao_problema, oco.data_registro, oco.status_resolucao, oco.id_usuario, oco.id_espaco)
            )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao criar ocorrência: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Ocorrência criada com sucesso"}


@router.put("/ocorrencia/{id_ocorrencia}")
async def atualizar_ocorrencia(id_ocorrencia: int, oco: Ocorrencia):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_ocorrencia FROM ocorrencia WHERE id_ocorrencia=%s", (id_ocorrencia,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Ocorrência não encontrada")
    try:
        cur.execute(
            "UPDATE ocorrencia SET descricao_problema=%s, data_registro=%s, status_resolucao=%s, id_usuario=%s, id_espaco=%s WHERE id_ocorrencia=%s",
            (oco.descricao_problema, oco.data_registro, oco.status_resolucao, oco.id_usuario, oco.id_espaco, id_ocorrencia)
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao atualizar: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Ocorrência atualizada"}


@router.patch("/ocorrencia/{id_ocorrencia}")
async def atualizar_ocorrencia_parcial(id_ocorrencia: int, oco: OcorrenciaUpdate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_ocorrencia FROM ocorrencia WHERE id_ocorrencia=%s", (id_ocorrencia,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Ocorrência não encontrada")

    campos = []
    valores = []
    for campo, valor in oco.dict(exclude_unset=True).items():
        campos.append(f"{campo}=%s")
        valores.append(valor)

    if not campos:
        cur.close()
        conn.close()
        raise HTTPException(400, "Nenhum campo informado para atualização")

    valores.append(id_ocorrencia)
    try:
        cur.execute(f"UPDATE ocorrencia SET {', '.join(campos)} WHERE id_ocorrencia=%s", tuple(valores))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao atualizar: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Ocorrência atualizada"}


@router.delete("/ocorrencia/{id_ocorrencia}")
async def deletar_ocorrencia(id_ocorrencia: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_ocorrencia FROM ocorrencia WHERE id_ocorrencia=%s", (id_ocorrencia,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Ocorrência não encontrada")
    try:
        cur.execute("DELETE FROM ocorrencia WHERE id_ocorrencia=%s", (id_ocorrencia,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao remover: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Ocorrência removida"}
