# =============================================================
# APLICACIÓN / CASO DE USO: Registrar Entrada
# RF1–RF7, RF21, RF27
#
# Orquesta el proceso completo de ingreso de un vehículo.
# Recibe sus dependencias por constructor (inyección de dependencias).
# NO sabe si los repositorios usan SQLite, PostgreSQL o memoria.
# =============================================================

from dominio.puertos.repositorios import (
    IVehiculoRepositorio, IPuestoRepositorio, IMovimientoRepositorio
)
from dominio.entidades.entidades import FabricaCarro, FabricaMoto
from dominio.estrategias.estrategias import EstrategiaValidacionPlaca


class RegistrarEntradaUseCase:
    """
    Caso de uso: registrar la entrada de un vehículo al parqueadero.

    Patrón Strategy conservado: recibe la estrategia de asignación
    como dependencia, permitiendo cambiarla en tiempo de ejecución.
    """

    def __init__(
        self,
        vehiculo_repo: IVehiculoRepositorio,
        puesto_repo: IPuestoRepositorio,
        movimiento_repo: IMovimientoRepositorio,
        estrategia  # EstrategiaAsignacion — Strategy pattern
    ):
        self._vehiculo_repo  = vehiculo_repo
        self._puesto_repo    = puesto_repo
        self._movimiento_repo = movimiento_repo
        self._estrategia     = estrategia
        self._validador      = EstrategiaValidacionPlaca()

    def ejecutar(self, placa: str, tipo: str) -> dict:
        """
        Ejecuta el caso de uso completo.
        Retorna dict con piso y numero del puesto asignado.
        """
        # RF4: validar formato de placa colombiana
        placa = self._validador.validar(placa, tipo)

        # RF5: verificar que el vehículo no esté ya dentro
        if self._vehiculo_repo.existe_por_placa(placa):
            raise ValueError("Ese vehículo ya está dentro del parqueadero.")

        # RF3: crear vehículo con Factory Method (conservado del original)
        if tipo == "Carro":
            vehiculo = FabricaCarro().crear_vehiculo(None, placa)
        elif tipo == "Moto":
            vehiculo = FabricaMoto().crear_vehiculo(None, placa)
        else:
            raise ValueError("Tipo de vehículo no válido. Usa 'Carro' o 'Moto'.")

        # RF6, RF8: asignar puesto con la estrategia activa (Strategy)
        puestos = self._puesto_repo.obtener_todos()
        puesto  = self._estrategia.buscar_puesto(puestos, vehiculo)
        if puesto is None:
            raise ValueError("No hay puestos disponibles. El parqueadero está lleno.")  # RF27

        # Persistir el vehículo, ocupar el puesto y registrar el movimiento
        id_v = self._vehiculo_repo.guardar(placa, tipo, puesto.id)
        self._puesto_repo.ocupar(puesto.id, id_v)
        self._movimiento_repo.registrar(id_v, "Entrada", puesto.id, puesto.piso, puesto.numero)

        return {"piso": puesto.piso, "numero": puesto.numero}
