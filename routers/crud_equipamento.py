from fastapi import APIRouter, HTTPException
from db import get_connection
from models import Equipamento, EquipamentoUpdate
from typing import List

router = APIRouter()


@router.get("/equipamentos", response_model=List[Equipamento])
async def listar_equipamentos():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_equipamento, num_patrimonio, nome, estado_conservacao, id_espaco FROM equipamento")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [Equipamento(id_equipamento=r[0], num_patrimonio=r[1], nome=r[2], estado_conservacao=r[3], id_espaco=r[4]) for r in rows]


@router.get("/equipamento/{id_equipamento}", response_model=Equipamento)
async def get_equipamento(id_equipamento: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_equipamento, num_patrimonio, nome, estado_conservacao, id_espaco FROM equipamento WHERE id_equipamento=%s", (id_equipamento,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return Equipamento(id_equipamento=row[0], num_patrimonio=row[1], nome=row[2], estado_conservacao=row[3], id_espaco=row[4])
    raise HTTPException(404, "Equipamento não encontrado")


@router.post("/equipamento")
async def criar_equipamento(equ: Equipamento):
    conn = get_connection()
    cur = conn.cursor()
    if equ.id_equipamento is not None:
        cur.execute("SELECT id_equipamento FROM equipamento WHERE id_equipamento=%s", (equ.id_equipamento,))
        if cur.fetchone():
            cur.close()
            conn.close()
            raise HTTPException(400, "Equipamento já existe")
    try:
        if equ.id_equipamento is not None:
            cur.execute(
                "INSERT INTO equipamento (id_equipamento, num_patrimonio, nome, estado_conservacao, id_espaco) VALUES (%s, %s, %s, %s, %s)",
                (equ.id_equipamento, equ.num_patrimonio, equ.nome, equ.estado_conservacao, equ.id_espaco)
            )
        else:
            cur.execute(
                "INSERT INTO equipamento (num_patrimonio, nome, estado_conservacao, id_espaco) VALUES (%s, %s, %s, %s)",
                (equ.num_patrimonio, equ.nome, equ.estado_conservacao, equ.id_espaco)
            )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao criar equipamento: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Equipamento criado com sucesso"}


@router.put("/equipamento/{id_equipamento}")
async def atualizar_equipamento(id_equipamento: int, equ: Equipamento):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_equipamento FROM equipamento WHERE id_equipamento=%s", (id_equipamento,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Equipamento não encontrado")
    try:
        cur.execute(
            "UPDATE equipamento SET num_patrimonio=%s, nome=%s, estado_conservacao=%s, id_espaco=%s WHERE id_equipamento=%s",
            (equ.num_patrimonio, equ.nome, equ.estado_conservacao, equ.id_espaco, id_equipamento)
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao atualizar: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Equipamento atualizado"}


@router.patch("/equipamento/{id_equipamento}")
async def atualizar_equipamento_parcial(id_equipamento: int, equ: EquipamentoUpdate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_equipamento FROM equipamento WHERE id_equipamento=%s", (id_equipamento,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Equipamento não encontrado")

    campos = []
    valores = []
    for campo, valor in equ.dict(exclude_unset=True).items():
        campos.append(f"{campo}=%s")
        valores.append(valor)

    if not campos:
        cur.close()
        conn.close()
        raise HTTPException(400, "Nenhum campo informado para atualização")

    valores.append(id_equipamento)
    try:
        cur.execute(f"UPDATE equipamento SET {', '.join(campos)} WHERE id_equipamento=%s", tuple(valores))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao atualizar: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Equipamento atualizado"}


@router.delete("/equipamento/{id_equipamento}")
async def deletar_equipamento(id_equipamento: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_equipamento FROM equipamento WHERE id_equipamento=%s", (id_equipamento,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Equipamento não encontrado")
    try:
        cur.execute("DELETE FROM equipamento WHERE id_equipamento=%s", (id_equipamento,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao remover: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Equipamento removido"}
