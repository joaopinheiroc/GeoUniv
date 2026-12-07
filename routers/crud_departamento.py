from fastapi import APIRouter, HTTPException
from db import get_connection
from models import Departamento, DepartamentoUpdate
from typing import List

router = APIRouter()


@router.get("/departamentos", response_model=List[Departamento])
async def listar_departamentos():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_depto, nome, centro_academico, id_chefe FROM departamento")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [Departamento(id_depto=r[0], nome=r[1], centro_academico=r[2], id_chefe=r[3]) for r in rows]


@router.get("/departamento/{id_depto}", response_model=Departamento)
async def get_departamento(id_depto: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_depto, nome, centro_academico, id_chefe FROM departamento WHERE id_depto=%s", (id_depto,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return Departamento(id_depto=row[0], nome=row[1], centro_academico=row[2], id_chefe=row[3])
    raise HTTPException(404, "Departamento não encontrado")


@router.post("/departamento")
async def criar_departamento(dep: Departamento):
    conn = get_connection()
    cur = conn.cursor()
    if dep.id_depto is not None:
        cur.execute("SELECT id_depto FROM departamento WHERE id_depto=%s", (dep.id_depto,))
        if cur.fetchone():
            cur.close()
            conn.close()
            raise HTTPException(400, "Departamento já existe")
    try:
        if dep.id_depto is not None:
            cur.execute(
                "INSERT INTO departamento (id_depto, nome, centro_academico, id_chefe) VALUES (%s, %s, %s, %s)",
                (dep.id_depto, dep.nome, dep.centro_academico, dep.id_chefe)
            )
        else:
            cur.execute(
                "INSERT INTO departamento (nome, centro_academico, id_chefe) VALUES (%s, %s, %s)",
                (dep.nome, dep.centro_academico, dep.id_chefe)
            )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao criar departamento: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Departamento criado com sucesso"}


@router.put("/departamento/{id_depto}")
async def atualizar_departamento(id_depto: int, dep: Departamento):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_depto FROM departamento WHERE id_depto=%s", (id_depto,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Departamento não encontrado")
    try:
        cur.execute(
            "UPDATE departamento SET nome=%s, centro_academico=%s, id_chefe=%s WHERE id_depto=%s",
            (dep.nome, dep.centro_academico, dep.id_chefe, id_depto)
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao atualizar: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Departamento atualizado"}


@router.patch("/departamento/{id_depto}")
async def atualizar_departamento_parcial(id_depto: int, dep: DepartamentoUpdate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_depto FROM departamento WHERE id_depto=%s", (id_depto,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Departamento não encontrado")

    campos = []
    valores = []
    for campo, valor in dep.dict(exclude_unset=True).items():
        campos.append(f"{campo}=%s")
        valores.append(valor)

    if not campos:
        cur.close()
        conn.close()
        raise HTTPException(400, "Nenhum campo informado para atualização")

    valores.append(id_depto)
    try:
        cur.execute(f"UPDATE departamento SET {', '.join(campos)} WHERE id_depto=%s", tuple(valores))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao atualizar: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Departamento atualizado"}


@router.delete("/departamento/{id_depto}")
async def deletar_departamento(id_depto: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_depto FROM departamento WHERE id_depto=%s", (id_depto,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Departamento não encontrado")
    try:
        cur.execute("DELETE FROM departamento WHERE id_depto=%s", (id_depto,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao remover: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Departamento removido"}
