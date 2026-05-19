# =============================================================
# CONTENEDOR DE DEPENDENCIAS
# Aquí se "cablea" toda la aplicación: se crean los adaptadores
# concretos y se inyectan en los servicios.
#
# Ventaja: para tests, basta con crear un contenedor_test.py
# que inyecte repositorios en memoria, sin tocar el dominio.
# =============================================================

from infraestructura.database import inicializar_db
from infraestructura.repositorios.vehiculo_repo_sqlite   import VehiculoRepositorioSQLite
from infraestructura.repositorios.puesto_repo_sqlite     import PuestoRepositorioSQLite
from infraestructura.repositorios.movimiento_repo_sqlite import MovimientoRepositorioSQLite
from infraestructura.repositorios.usuario_repo_sqlite    import UsuarioRepositorioSQLite
from aplicacion.servicios import SistemaParqueaderoService, ServicioAutenticacion
from presentacion.viewmodel.viewmodel import ParqueaderoViewModel, LoginViewModel

# 1. Inicializar base de datos
inicializar_db()

# 2. Crear adaptadores concretos (implementaciones de los puertos)
_vehiculo_repo   = VehiculoRepositorioSQLite()
_puesto_repo     = PuestoRepositorioSQLite()
_movimiento_repo = MovimientoRepositorioSQLite()
_usuario_repo    = UsuarioRepositorioSQLite()

# 3. Crear servicios inyectando los repositorios (Principio D de SOLID)
_servicio      = SistemaParqueaderoService(_vehiculo_repo, _puesto_repo, _movimiento_repo)
_servicio_auth = ServicioAutenticacion(_usuario_repo)

# 4. Crear ViewModels listos para la capa HTTP
viewmodel       = ParqueaderoViewModel(_servicio)
login_viewmodel = LoginViewModel(_servicio_auth)
