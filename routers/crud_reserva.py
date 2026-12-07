from fastapi import APIRouter, HTTPException
from db import get_connection
from models import Reserva, ReservaUpdate
from typing import List

router = APIRouter()


@router.get("/reservas", response_model=List[Reserva])
async def listar_reservas():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_reserva, data_hora_inicio, data_hora_fim, status, id_usuario, id_espaco FROM reserva")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [Reserva(id_reserva=r[0], data_hora_inicio=r[1], data_hora_fim=r[2], status=r[3], id_usuario=r[4], id_espaco=r[5]) for r in rows]


@router.get("/reserva/{id_reserva}", response_model=Reserva)
async def get_reserva(id_reserva: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_reserva, data_hora_inicio, data_hora_fim, status, id_usuario, id_espaco FROM reserva WHERE id_reserva=%s", (id_reserva,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return Reserva(id_reserva=row[0], data_hora_inicio=row[1], data_hora_fim=row[2], status=row[3], id_usuario=row[4], id_espaco=row[5])
    raise HTTPException(404, "Reserva não encontrada")


@router.post("/reserva")
async def criar_reserva(res: Reserva):
    conn = get_connection()
    cur = conn.cursor()
    if res.id_reserva is not None:
        cur.execute("SELECT id_reserva FROM reserva WHERE id_reserva=%s", (res.id_reserva,))
        if cur.fetchone():
            cur.close()
            conn.close()
            raise HTTPException(400, "Reserva já existe")
    try:
        if res.id_reserva is not None:
            cur.execute(
                "INSERT INTO reserva (id_reserva, data_hora_inicio, data_hora_fim, status, id_usuario, id_espaco) VALUES (%s, %s, %s, %s, %s, %s)",
                (res.id_reserva, res.data_hora_inicio, res.data_hora_fim, res.status, res.id_usuario, res.id_espaco)
            )
        else:
            cur.execute(
                "INSERT INTO reserva (data_hora_inicio, data_hora_fim, status, id_usuario, id_espaco) VALUES (%s, %s, %s, %s, %s)",
                (res.data_hora_inicio, res.data_hora_fim, res.status, res.id_usuario, res.id_espaco)
            )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao criar reserva: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Reserva criada com sucesso"}


@router.put("/reserva/{id_reserva}")
async def atualizar_reserva(id_reserva: int, res: Reserva):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_reserva FROM reserva WHERE id_reserva=%s", (id_reserva,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Reserva não encontrada")
    try:
        cur.execute(
            "UPDATE reserva SET data_hora_inicio=%s, data_hora_fim=%s, status=%s, id_usuario=%s, id_espaco=%s WHERE id_reserva=%s",
            (res.data_hora_inicio, res.data_hora_fim, res.status, res.id_usuario, res.id_espaco, id_reserva)
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao atualizar: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Reserva atualizada"}


@router.patch("/reserva/{id_reserva}")
async def atualizar_reserva_parcial(id_reserva: int, res: ReservaUpdate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_reserva FROM reserva WHERE id_reserva=%s", (id_reserva,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Reserva não encontrada")

    campos = []
    valores = []
    for campo, valor in res.dict(exclude_unset=True).items():
        campos.append(f"{campo}=%s")
        valores.append(valor)

    if not campos:
        cur.close()
        conn.close()
        raise HTTPException(400, "Nenhum campo informado para atualização")

    valores.append(id_reserva)
    try:
        cur.execute(f"UPDATE reserva SET {', '.join(campos)} WHERE id_reserva=%s", tuple(valores))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao atualizar: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Reserva atualizada"}


@router.delete("/reserva/{id_reserva}")
async def deletar_reserva(id_reserva: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_reserva FROM reserva WHERE id_reserva=%s", (id_reserva,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Reserva não encontrada")
    try:
        cur.execute("DELETE FROM reserva WHERE id_reserva=%s", (id_reserva,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao remover: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Reserva removida"}
