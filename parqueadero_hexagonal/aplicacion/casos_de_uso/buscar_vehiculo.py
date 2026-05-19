# =============================================================
# APLICACIÓN / CASO DE USO: Buscar Vehículo
# RF13, RF14, RF15
# =============================================================

from dominio.puertos.repositorios import IVehiculoRepositorio, IPuestoRepositorio
from dominio.estrategias.estrategias import EstrategiaValidacionPlaca


class BuscarVehiculoUseCase:
    """Caso de uso: localizar un vehículo dentro del parqueadero."""

    def __init__(
        self,
        vehiculo_repo: IVehiculoRepositorio,
        puesto_repo: IPuestoRepositorio
    ):
        self._vehiculo_repo = vehiculo_repo
        self._puesto_repo   = puesto_repo
        self._validador     = EstrategiaValidacionPlaca()

    def ejecutar(self, placa: str) -> dict:
        """
        Retorna dict con tipo, piso y numero del vehículo buscado.
        Lanza ValueError si no está en el parqueadero.
        """
        placa = self._validador.validar_flexible(placa)

        puesto = self._puesto_repo.buscar_por_placa(placa)
        if not puesto:
            raise ValueError("El vehículo no está en el parqueadero.")

        vehiculo = self._vehiculo_repo.buscar_por_placa(placa)

        return {
            "tipo": vehiculo.tipo,
            "piso": puesto.piso,
            "numero": puesto.numero
        }
