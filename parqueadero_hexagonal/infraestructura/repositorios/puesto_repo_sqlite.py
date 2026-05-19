# =============================================================
# INFRAESTRUCTURA / ADAPTADOR: PuestoRepositorioSQLite
# Implementa el puerto IPuestoRepositorio usando SQLite.
# =============================================================

from dominio.puertos.repositorios import IPuestoRepositorio
from dominio.entidades.entidades import Vehiculo, Puesto
from infraestructura.database import get_connection


class PuestoRepositorioSQLite(IPuestoRepositorio):

    def obtener_todos(self) -> list:
        conn = get_connection()
        rows = conn.execute("""
            SELECT p.*, v.placa, v.tipo as tipo_v
            FROM puestos p
            LEFT JOIN vehiculos v ON p.id_vehiculo = v.id
            ORDER BY p.piso, p.numero
        """).fetchall()
        conn.close()
        puestos = []
        for row in rows:
            vehiculo = None
            if row["id_vehiculo"]:
                vehiculo = Vehiculo(
                    row["id_vehiculo"], row["placa"],
                    row["tipo_v"], row["id"]
                )
            puestos.append(Puesto(
                row["id"], row["piso"], row["numero"],
                row["estado"], vehiculo
            ))
        return puestos

    def buscar_por_placa(self, placa: str):
        conn = get_connection()
        row  = conn.execute("""
            SELECT p.* FROM puestos p
            JOIN vehiculos v ON p.id_vehiculo = v.id
            WHERE v.placa = ?
        """, (placa,)).fetchone()
        conn.close()
        if not row:
            return None
        return Puesto(row["id"], row["piso"], row["numero"], row["estado"])

    def ocupar(self, id_puesto: int, id_vehiculo: int) -> None:
        conn = get_connection()
        conn.execute("""
            UPDATE puestos SET estado = 'Ocupado', id_vehiculo = ?
            WHERE id = ?
        """, (id_vehiculo, id_puesto))
        conn.commit()
        conn.close()

    def liberar(self, id_puesto: int) -> None:
        conn = get_connection()
        conn.execute("""
            UPDATE puestos SET estado = 'Libre', id_vehiculo = NULL
            WHERE id = ?
        """, (id_puesto,))
        conn.commit()
        conn.close()
