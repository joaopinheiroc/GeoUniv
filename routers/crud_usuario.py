from fastapi import APIRouter, HTTPException
from db import get_connection
from models import Usuario, UsuarioUpdate
from typing import List

router = APIRouter()


@router.get("/usuarios", response_model=List[Usuario])
async def listar_usuarios():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_usuario, matricula, nome, email, id_depto FROM usuario")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return [Usuario(id_usuario=r[0], matricula=r[1], nome=r[2], email=r[3], id_depto=r[4]) for r in rows]


@router.get("/usuario/{id_usuario}", response_model=Usuario)
async def get_usuario(id_usuario: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_usuario, matricula, nome, email, id_depto FROM usuario WHERE id_usuario=%s", (id_usuario,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return Usuario(id_usuario=row[0], matricula=row[1], nome=row[2], email=row[3], id_depto=row[4])
    raise HTTPException(404, "Usuário não encontrado")


@router.post("/usuario")
async def criar_usuario(usu: Usuario):
    conn = get_connection()
    cur = conn.cursor()
    if usu.id_usuario is not None:
        cur.execute("SELECT id_usuario FROM usuario WHERE id_usuario=%s", (usu.id_usuario,))
        if cur.fetchone():
            cur.close()
            conn.close()
            raise HTTPException(400, "Usuário já existe")
    try:
        if usu.id_usuario is not None:
            cur.execute(
                "INSERT INTO usuario (id_usuario, matricula, nome, email, id_depto) VALUES (%s, %s, %s, %s, %s)",
                (usu.id_usuario, usu.matricula, usu.nome, usu.email, usu.id_depto)
            )
        else:
            cur.execute(
                "INSERT INTO usuario (matricula, nome, email, id_depto) VALUES (%s, %s, %s, %s)",
                (usu.matricula, usu.nome, usu.email, usu.id_depto)
            )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao criar usuário: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Usuário criado com sucesso"}


@router.put("/usuario/{id_usuario}")
async def atualizar_usuario(id_usuario: int, usu: Usuario):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_usuario FROM usuario WHERE id_usuario=%s", (id_usuario,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Usuário não encontrado")
    try:
        cur.execute(
            "UPDATE usuario SET matricula=%s, nome=%s, email=%s, id_depto=%s WHERE id_usuario=%s",
            (usu.matricula, usu.nome, usu.email, usu.id_depto, id_usuario)
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao atualizar: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Usuário atualizado"}


@router.patch("/usuario/{id_usuario}")
async def atualizar_usuario_parcial(id_usuario: int, usu: UsuarioUpdate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_usuario FROM usuario WHERE id_usuario=%s", (id_usuario,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Usuário não encontrado")

    campos = []
    valores = []
    for campo, valor in usu.dict(exclude_unset=True).items():
        campos.append(f"{campo}=%s")
        valores.append(valor)

    if not campos:
        cur.close()
        conn.close()
        raise HTTPException(400, "Nenhum campo informado para atualização")

    valores.append(id_usuario)
    try:
        cur.execute(f"UPDATE usuario SET {', '.join(campos)} WHERE id_usuario=%s", tuple(valores))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao atualizar: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Usuário atualizado"}


@router.delete("/usuario/{id_usuario}")
async def deletar_usuario(id_usuario: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_usuario FROM usuario WHERE id_usuario=%s", (id_usuario,))
    if not cur.fetchone():
        cur.close()
        conn.close()
        raise HTTPException(404, "Usuário não encontrado")
    try:
        cur.execute("DELETE FROM usuario WHERE id_usuario=%s", (id_usuario,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, f"Erro ao remover: {e}")
    finally:
        cur.close()
        conn.close()
    return {"msg": "Usuário removido"}
