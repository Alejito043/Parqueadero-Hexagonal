# =============================================================
# INFRAESTRUCTURA / ADAPTADOR: VehiculoRepositorioSQLite
# Implementa el puerto IVehiculoRepositorio usando SQLite.
# Si mañana se migra a PostgreSQL, solo se reemplaza esta clase.
# =============================================================

from dominio.puertos.repositorios import IVehiculoRepositorio
from dominio.entidades.entidades import Carro, Moto
from infraestructura.database import get_connection


class VehiculoRepositorioSQLite(IVehiculoRepositorio):

    def existe_por_placa(self, placa: str) -> bool:
        conn = get_connection()
        row  = conn.execute(
            "SELECT id FROM vehiculos WHERE placa = ?", (placa,)
        ).fetchone()
        conn.close()
        return row is not None

    def guardar(self, placa: str, tipo: str, id_puesto: int) -> int:
        conn = get_connection()
        cur  = conn.execute(
            "INSERT INTO vehiculos (placa, tipo, id_puesto) VALUES (?, ?, ?)",
            (placa, tipo, id_puesto)
        )
        id_nuevo = cur.lastrowid
        conn.commit()
        conn.close()
        return id_nuevo

    def buscar_por_placa(self, placa: str):
        conn = get_connection()
        row  = conn.execute(
            "SELECT * FROM vehiculos WHERE placa = ?", (placa,)
        ).fetchone()
        conn.close()
        if not row:
            return None
        if row["tipo"] == "Carro":
            return Carro(row["id"], row["placa"], row["id_puesto"])
        return Moto(row["id"], row["placa"], row["id_puesto"])

    def eliminar_por_placa(self, placa: str) -> None:
        conn = get_connection()
        conn.execute("DELETE FROM vehiculos WHERE placa = ?", (placa,))
        conn.commit()
        conn.close()
