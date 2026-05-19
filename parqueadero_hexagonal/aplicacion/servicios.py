# =============================================================
# APLICACIÓN / SERVICIO PRINCIPAL
# PATRÓN FACADE — orquesta todos los casos de uso.
# Es el único punto de entrada para la capa de presentación.
#
# Cambio respecto al original:
#   - Ya no crea repositorios internamente (sin "self.repo = XRepository()")
#   - Los recibe por constructor (Inyección de Dependencias — principio D SOLID)
#   - Delega cada operación a su caso de uso correspondiente
# =============================================================

from dominio.puertos.repositorios import (
    IVehiculoRepositorio, IPuestoRepositorio,
    IMovimientoRepositorio, IUsuarioRepositorio
)
from dominio.estrategias.estrategias import EstrategiaPorTipo
from aplicacion.casos_de_uso.registrar_entrada import RegistrarEntradaUseCase
from aplicacion.casos_de_uso.registrar_salida import RegistrarSalidaUseCase
from aplicacion.casos_de_uso.buscar_vehiculo import BuscarVehiculoUseCase
from aplicacion.casos_de_uso.cambiar_estrategia import CambiarEstrategiaUseCase


class SistemaParqueaderoService:
    """
    FACADE — punto de entrada único para la presentación.

    El ViewModel sigue hablando solo con esta clase,
    exactamente como antes. La diferencia interna es que
    ahora delega a casos de uso en lugar de implementar todo aquí.
    """

    def __init__(
        self,
        vehiculo_repo: IVehiculoRepositorio,
        puesto_repo: IPuestoRepositorio,
        movimiento_repo: IMovimientoRepositorio
    ):
        # Estrategia inicial (RF8: por tipo de vehículo)
        self._estrategia       = EstrategiaPorTipo()
        self._estrategia_nombre = "tipo"

        # Repositorios inyectados (no creados aquí)
        self._vehiculo_repo   = vehiculo_repo
        self._puesto_repo     = puesto_repo
        self._movimiento_repo = movimiento_repo

        # Casos de uso
        self._uc_cambiar_estrategia = CambiarEstrategiaUseCase()
        self._construir_casos_de_uso()

    def _construir_casos_de_uso(self):
        """Instancia los casos de uso con la estrategia actual."""
        self._uc_registrar_entrada = RegistrarEntradaUseCase(
            self._vehiculo_repo,
            self._puesto_repo,
            self._movimiento_repo,
            self._estrategia
        )
        self._uc_registrar_salida = RegistrarSalidaUseCase(
            self._vehiculo_repo,
            self._puesto_repo,
            self._movimiento_repo
        )
        self._uc_buscar = BuscarVehiculoUseCase(
            self._vehiculo_repo,
            self._puesto_repo
        )

    # RF1–RF7, RF21, RF27
    def registrar_entrada(self, placa: str, tipo: str) -> dict:
        return self._uc_registrar_entrada.ejecutar(placa, tipo)

    # RF4, RF10, RF11, RF12, RF21
    def registrar_salida(self, placa: str) -> dict:
        return self._uc_registrar_salida.ejecutar(placa)

    # RF13, RF14, RF15
    def buscar_vehiculo(self, placa: str) -> dict:
        return self._uc_buscar.ejecutar(placa)

    # RF9: cambia la estrategia activa en tiempo de ejecución
    def cambiar_estrategia(self, nombre: str) -> None:
        self._estrategia, self._estrategia_nombre = \
            self._uc_cambiar_estrategia.ejecutar(nombre)
        # Reconstruir casos de uso con la nueva estrategia
        self._construir_casos_de_uso()

    # RF16–RF22: estado completo para el ViewModel
    def get_estado_completo(self):
        puestos    = self._puesto_repo.obtener_todos()
        historial  = self._movimiento_repo.obtener_historial()
        estadisticas = self._calcular_estadisticas(puestos)
        return puestos, estadisticas, historial, self._estrategia_nombre

    def _calcular_estadisticas(self, puestos) -> dict:
        """RF18, RF19, RF20: calcula totales y ocupación."""
        total    = len(puestos)
        libres   = sum(1 for p in puestos if p.esta_libre())
        ocupados = total - libres
        porcentaje = round((ocupados / total) * 100, 1) if total else 0
        return {
            "totalCupos":          total,
            "cuposOcupados":       ocupados,
            "cuposLibres":         libres,
            "porcentajeOcupacion": porcentaje
        }


# ── Servicio de Autenticación ─────────────────────────────────

class ServicioAutenticacion:
    """
    Facade para autenticación. Recibe el repositorio por constructor.
    """

    def __init__(self, usuario_repo: IUsuarioRepositorio):
        self._repo = usuario_repo

    def registrar_usuario(self, usuario: str, email: str,
                          contrasena: str, rol: str = "operador") -> int:
        from aplicacion.casos_de_uso.autenticar_usuario import RegistrarUsuarioUseCase
        return RegistrarUsuarioUseCase(self._repo).ejecutar(
            usuario, email, contrasena, contrasena, rol
        )

    def registrar_usuario_con_confirmacion(self, usuario: str, email: str,
                                           contrasena: str, contrasena_confirm: str,
                                           rol: str = "operador") -> int:
        from aplicacion.casos_de_uso.autenticar_usuario import RegistrarUsuarioUseCase
        return RegistrarUsuarioUseCase(self._repo).ejecutar(
            usuario, email, contrasena, contrasena_confirm, rol
        )

    def autenticar(self, usuario: str, contrasena: str):
        from aplicacion.casos_de_uso.autenticar_usuario import AutenticarUsuarioUseCase
        return AutenticarUsuarioUseCase(self._repo).ejecutar(usuario, contrasena)

    def obtener_usuario_por_id(self, id_usuario: int):
        return self._repo.obtener_por_id(id_usuario)

    def obtener_usuario_por_nombre(self, usuario: str):
        return self._repo.obtener_por_usuario(usuario)
