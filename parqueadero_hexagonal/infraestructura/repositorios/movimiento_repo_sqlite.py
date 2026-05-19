# =============================================================
# INFRAESTRUCTURA / ADAPTADOR: MovimientoRepositorioSQLite
# Implementa el puerto IMovimientoRepositorio usando SQLite.
# =============================================================

from dominio.puertos.repositorios import IMovimientoRepositorio
from dominio.entidades.entidades import Movimiento
from infraestructura.database import get_connection


class MovimientoRepositorioSQLite(IMovimientoRepositorio):

    def registrar(self, id_vehiculo: int, tipo: str, id_puesto: int,
                  piso: int, numero_puesto: int) -> None:
        conn = get_connection()
        conn.execute("""
            INSERT INTO entradas_salidas
                (id_vehiculo, tipo, id_puesto, piso, numero_puesto)
            VALUES (?, ?, ?, ?, ?)
        """, (id_vehiculo, tipo, id_puesto, piso, numero_puesto))
        conn.commit()
        conn.close()

    def obtener_historial(self, limite: int = 20) -> list:
        conn = get_connection()
        rows = conn.execute("""
            SELECT es.*, v.placa, v.tipo as tipo_v
            FROM entradas_salidas es
            JOIN vehiculos v ON es.id_vehiculo = v.id
            ORDER BY es.fecha_hora DESC
            LIMIT ?
        """, (limite,)).fetchall()
        conn.close()
        return [
            Movimiento(
                r["id"], r["placa"], r["tipo_v"],
                r["tipo"], r["piso"], r["numero_puesto"], r["fecha_hora"]
            )
            for r in rows
        ]
