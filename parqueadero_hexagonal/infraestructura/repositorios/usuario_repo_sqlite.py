# =============================================================
# INFRAESTRUCTURA / ADAPTADOR: UsuarioRepositorioSQLite
# Implementa el puerto IUsuarioRepositorio usando SQLite.
# =============================================================

from dominio.puertos.repositorios import IUsuarioRepositorio
from dominio.entidades.entidades import Usuario
from infraestructura.database import get_connection


class UsuarioRepositorioSQLite(IUsuarioRepositorio):

    def crear(self, usuario: str, email: str, password_hash: str,
              rol: str = "operador") -> int:
        conn = get_connection()
        try:
            cur = conn.execute("""
                INSERT INTO usuarios (usuario, email, password_hash, rol, activo)
                VALUES (?, ?, ?, ?, 1)
            """, (usuario, email, password_hash, rol))
            id_nuevo = cur.lastrowid
            conn.commit()
            return id_nuevo
        finally:
            conn.close()

    def obtener_por_usuario(self, usuario: str):
        conn = get_connection()
        row  = conn.execute(
            "SELECT * FROM usuarios WHERE usuario = ?", (usuario,)
        ).fetchone()
        conn.close()
        return self._row_a_usuario(row) if row else None

    def obtener_por_email(self, email: str):
        conn = get_connection()
        row  = conn.execute(
            "SELECT * FROM usuarios WHERE email = ?", (email,)
        ).fetchone()
        conn.close()
        return self._row_a_usuario(row) if row else None

    def obtener_por_id(self, id_usuario: int):
        conn = get_connection()
        row  = conn.execute(
            "SELECT * FROM usuarios WHERE id = ?", (id_usuario,)
        ).fetchone()
        conn.close()
        return self._row_a_usuario(row) if row else None

    def existe_usuario(self, usuario: str) -> bool:
        conn = get_connection()
        row  = conn.execute(
            "SELECT id FROM usuarios WHERE usuario = ?", (usuario,)
        ).fetchone()
        conn.close()
        return row is not None

    def existe_email(self, email: str) -> bool:
        conn = get_connection()
        row  = conn.execute(
            "SELECT id FROM usuarios WHERE email = ?", (email,)
        ).fetchone()
        conn.close()
        return row is not None

    def _row_a_usuario(self, row) -> Usuario:
        return Usuario(
            row["id"], row["usuario"], row["email"],
            row["password_hash"], row["rol"], bool(row["activo"])
        )
