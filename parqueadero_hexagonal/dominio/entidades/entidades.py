# =============================================================
# DOMINIO / ENTIDADES
# Capa más interna de la arquitectura hexagonal.
# NO importa nada externo (ni BD, ni Flask, ni repositorios).
# Contiene las reglas de negocio más puras del sistema.
#
# Patrones conservados:
#   - Factory Method: FabricaVehiculo, FabricaCarro, FabricaMoto
# =============================================================


# ── FACTORY METHOD ────────────────────────────────────────────

class Vehiculo:
    """
    Entidad base que representa un vehículo en el parqueadero.
    RF2, RF3: tipo base para Carro y Moto.
    """
    def __init__(self, id, placa, tipo, id_puesto=None):
        self.id = id
        self.placa = placa
        self.tipo = tipo
        self.id_puesto = id_puesto

    def to_dict(self):
        return {"id": self.id, "placa": self.placa, "tipo": self.tipo}


class Carro(Vehiculo):
    """RF3: tipo concreto creado por FabricaCarro."""
    def __init__(self, id, placa, id_puesto=None):
        super().__init__(id, placa, "Carro", id_puesto)


class Moto(Vehiculo):
    """RF3: tipo concreto creado por FabricaMoto."""
    def __init__(self, id, placa, id_puesto=None):
        super().__init__(id, placa, "Moto", id_puesto)


class FabricaVehiculo:
    """Interfaz base del Factory Method."""
    def crear_vehiculo(self, id, placa):
        raise NotImplementedError


class FabricaCarro(FabricaVehiculo):
    """RF3: fábrica concreta para Carros."""
    def crear_vehiculo(self, id, placa):
        return Carro(id, placa)


class FabricaMoto(FabricaVehiculo):
    """RF3: fábrica concreta para Motos."""
    def crear_vehiculo(self, id, placa):
        return Moto(id, placa)


# ── PUESTO ───────────────────────────────────────────────────

class Puesto:
    """
    Entidad que representa un espacio físico del parqueadero.
    RF16, RF17: tiene piso, numero y estado (Libre / Ocupado).
    """
    def __init__(self, id, piso, numero, estado="Libre", vehiculo=None):
        self.id = id
        self.piso = piso
        self.numero = numero
        self.estado = estado
        self.vehiculo = vehiculo  # objeto Vehiculo o None

    def esta_libre(self):
        """RF17: True si el puesto no tiene vehículo asignado."""
        return self.estado == "Libre"

    def to_dict(self):
        """RF16, RF17: serializa para la Vista."""
        return {
            "id": self.id,
            "piso": self.piso,
            "numero": self.numero,
            "libre": self.esta_libre(),
            "vehiculo": self.vehiculo.to_dict() if self.vehiculo else None
        }


# ── USUARIO ───────────────────────────────────────────────────

class Usuario:
    """
    Entidad que representa un usuario del sistema.
    Roles: admin (acceso total), operador (operaciones básicas).
    """
    def __init__(self, id, usuario, email, password_hash, rol="operador", activo=True):
        self.id = id
        self.usuario = usuario
        self.email = email
        self.password_hash = password_hash
        self.rol = rol
        self.activo = activo

    def to_dict(self, incluir_password=False):
        datos = {
            "id": self.id,
            "usuario": self.usuario,
            "email": self.email,
            "rol": self.rol,
            "activo": self.activo
        }
        if incluir_password:
            datos["password_hash"] = self.password_hash
        return datos

    def es_admin(self):
        return self.rol == "admin"


# ── PISO ─────────────────────────────────────────────────────

class Piso:
    """Entidad que agrupa los puestos de un mismo nivel."""
    def __init__(self, id, numero_piso, total_puestos=5):
        self.id = id
        self.numero_piso = numero_piso
        self.total_puestos = total_puestos

    def to_dict(self):
        return {
            "id": self.id,
            "numero_piso": self.numero_piso,
            "total_puestos": self.total_puestos
        }


# ── MOVIMIENTO ───────────────────────────────────────────────

class Movimiento:
    """
    Entidad que representa un evento de entrada o salida.
    RF21, RF22: almacena tipo, placa, piso, puesto y fecha.
    """
    def __init__(self, id, placa, tipo_vehiculo, tipo_movimiento,
                 piso, numero_puesto, fecha_hora=None):
        self.id = id
        self.placa = placa
        self.tipo_vehiculo = tipo_vehiculo       # Carro / Moto
        self.tipo_movimiento = tipo_movimiento   # Entrada / Salida
        self.piso = piso
        self.numero_puesto = numero_puesto
        self.fecha_hora = fecha_hora

    def to_dict(self):
        return {
            "id": self.id,
            "placa": self.placa,
            "tipo_vehiculo": self.tipo_vehiculo,
            "tipo": self.tipo_movimiento.lower(),
            "piso": self.piso,
            "numero": self.numero_puesto,
            "fecha_hora": self.fecha_hora
        }
