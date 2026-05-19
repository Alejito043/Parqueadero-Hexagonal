# =============================================================
# DOMINIO / PUERTOS
# Los puertos son contratos (interfaces abstractas) que define
# el dominio para comunicarse con el mundo exterior.
#
# PUERTOS DE SALIDA: lo que el dominio necesita del exterior
#   (repositorios de datos). El dominio los define; la
#   infraestructura los implementa.
#
# Principio D de SOLID: el dominio depende de abstracciones,
# no de implementaciones concretas (SQLite, PostgreSQL, etc.)
# =============================================================

from abc import ABC, abstractmethod


# ── Puerto: Repositorio de Vehículos ─────────────────────────

class IVehiculoRepositorio(ABC):
    """
    Contrato que cualquier repositorio de vehículos debe cumplir.
    El dominio solo conoce este contrato, nunca la implementación concreta.
    """

    @abstractmethod
    def existe_por_placa(self, placa: str) -> bool:
        """RF5: verifica si un vehículo ya está registrado."""
        pass

    @abstractmethod
    def guardar(self, placa: str, tipo: str, id_puesto: int) -> int:
        """RF3, RF6: persiste el vehículo y retorna su ID."""
        pass

    @abstractmethod
    def buscar_por_placa(self, placa: str):
        """RF14: retorna el vehículo si existe, o None."""
        pass

    @abstractmethod
    def eliminar_por_placa(self, placa: str) -> None:
        """RF12: elimina el vehículo al registrar su salida."""
        pass


# ── Puerto: Repositorio de Puestos ───────────────────────────

class IPuestoRepositorio(ABC):
    """Contrato para el repositorio de puestos del parqueadero."""

    @abstractmethod
    def obtener_todos(self) -> list:
        """RF16, RF17: lista completa de puestos con su estado."""
        pass

    @abstractmethod
    def buscar_por_placa(self, placa: str):
        """RF11, RF14: encuentra el puesto ocupado por una placa."""
        pass

    @abstractmethod
    def ocupar(self, id_puesto: int, id_vehiculo: int) -> None:
        """RF6: marca el puesto como Ocupado y enlaza el vehículo."""
        pass

    @abstractmethod
    def liberar(self, id_puesto: int) -> None:
        """RF12: marca el puesto como Libre y quita el enlace."""
        pass


# ── Puerto: Repositorio de Movimientos ───────────────────────

class IMovimientoRepositorio(ABC):
    """Contrato para el repositorio del historial de movimientos."""

    @abstractmethod
    def registrar(self, id_vehiculo: int, tipo: str, id_puesto: int,
                  piso: int, numero_puesto: int) -> None:
        """RF21: persiste un evento de entrada o salida."""
        pass

    @abstractmethod
    def obtener_historial(self, limite: int = 20) -> list:
        """RF22: retorna los últimos movimientos ordenados por fecha."""
        pass


# ── Puerto: Repositorio de Usuarios ──────────────────────────

class IUsuarioRepositorio(ABC):
    """Contrato para el repositorio de usuarios del sistema."""

    @abstractmethod
    def crear(self, usuario: str, email: str, password_hash: str, rol: str) -> int:
        """Crea un nuevo usuario y retorna su ID."""
        pass

    @abstractmethod
    def obtener_por_usuario(self, usuario: str):
        """Busca un usuario por nombre. Retorna Usuario o None."""
        pass

    @abstractmethod
    def obtener_por_email(self, email: str):
        """Busca un usuario por email. Retorna Usuario o None."""
        pass

    @abstractmethod
    def obtener_por_id(self, id_usuario: int):
        """Obtiene un usuario por ID. Retorna Usuario o None."""
        pass

    @abstractmethod
    def existe_usuario(self, usuario: str) -> bool:
        """Retorna True si el nombre de usuario ya existe."""
        pass

    @abstractmethod
    def existe_email(self, email: str) -> bool:
        """Retorna True si el email ya está registrado."""
        pass
