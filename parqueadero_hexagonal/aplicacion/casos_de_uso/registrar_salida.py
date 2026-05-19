# =============================================================
# APLICACIÓN / CASO DE USO: Registrar Salida
# RF4, RF10, RF11, RF12, RF21
# =============================================================

from dominio.puertos.repositorios import (
    IVehiculoRepositorio, IPuestoRepositorio, IMovimientoRepositorio
)
from dominio.estrategias.estrategias import EstrategiaValidacionPlaca


class RegistrarSalidaUseCase:
    """Caso de uso: registrar la salida de un vehículo del parqueadero."""

    def __init__(
        self,
        vehiculo_repo: IVehiculoRepositorio,
        puesto_repo: IPuestoRepositorio,
        movimiento_repo: IMovimientoRepositorio
    ):
        self._vehiculo_repo   = vehiculo_repo
        self._puesto_repo     = puesto_repo
        self._movimiento_repo = movimiento_repo
        self._validador       = EstrategiaValidacionPlaca()

    def ejecutar(self, placa: str) -> dict:
        """
        Ejecuta el caso de uso completo.
        Retorna dict con piso y numero del puesto liberado.
        """
        # RF4: validar placa flexible (sin necesitar el tipo)
        placa = self._validador.validar_flexible(placa)

        # RF11: verificar que el vehículo esté adentro
        vehiculo = self._vehiculo_repo.buscar_por_placa(placa)
        if not vehiculo:
            raise ValueError("No se encontró un vehículo con esa placa.")

        # RF12: liberar el puesto
        puesto = self._puesto_repo.buscar_por_placa(placa)
        if puesto is None:
            raise ValueError("No se encontró un puesto asociado a ese vehículo.")

        self._puesto_repo.liberar(puesto.id)

        # RF21: registrar el movimiento de salida
        self._movimiento_repo.registrar(
            vehiculo.id, "Salida", puesto.id, puesto.piso, puesto.numero
        )

        # Eliminar el vehículo del registro activo
        self._vehiculo_repo.eliminar_por_placa(placa)

        return {"piso": puesto.piso, "numero": puesto.numero}
