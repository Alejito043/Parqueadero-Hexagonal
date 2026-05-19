# =============================================================
# PRESENTACIÓN / VIEWMODEL
# Transforma y expone los datos del Servicio en el formato
# exacto que necesita la Vista (index.html).
#
# Esta capa NO CAMBIA respecto al original — MVVM se conserva
# intacto. Solo se movió de carpeta.
# =============================================================

from aplicacion.servicios import SistemaParqueaderoService, ServicioAutenticacion


class ParqueaderoViewModel:
    """
    ViewModel principal del sistema.

    Propiedades expuestas a la Vista:
      - totalCupos, cuposOcupados, cuposLibres   (RF18, RF19, RF20)
      - matrizPuestos  (estado agrupado por piso) (RF16, RF17)
      - historialMovimientos                      (RF22)
      - mensajeOperacion                          (RF7, RF11, RF15)
      - estrategiaActual                          (RF9)
    """

    def __init__(self, servicio: SistemaParqueaderoService):
        self._servicio = servicio

    # ── Lógica de presentación ────────────────────────────────

    def _preparar_matriz_puestos(self, puestos):
        """RF16, RF17: agrupa puestos por piso para la Vista."""
        matriz = {}
        for p in puestos:
            key = str(p.piso)
            if key not in matriz:
                matriz[key] = []
            matriz[key].append(p.to_dict())
        return matriz

    def _formatear_historial(self, movimientos):
        """RF22: convierte objetos Movimiento a dicts."""
        return [m.to_dict() for m in movimientos]

    # ── Comando: cargarEstado ─────────────────────────────────

    def cargarEstado(self):
        """RF16–RF22: recopila todo el estado del parqueadero."""
        puestos, estadisticas, historial, estrategia = \
            self._servicio.get_estado_completo()

        return {
            "totalCupos":           estadisticas["totalCupos"],
            "cuposOcupados":        estadisticas["cuposOcupados"],
            "cuposLibres":          estadisticas["cuposLibres"],
            "porcentajeOcupacion":  estadisticas["porcentajeOcupacion"],
            "matrizPuestos":        self._preparar_matriz_puestos(puestos),
            "historialMovimientos": self._formatear_historial(historial),
            "estrategiaActual":     estrategia,
        }

    # ── Comando: registrarEntrada ─────────────────────────────

    def registrarEntrada(self, placa, tipo):
        """RF1–RF7, RF21, RF27: orquesta el ingreso de un vehículo."""
        resultado = self._servicio.registrar_entrada(placa, tipo)
        return {
            "ok": True,
            "mensajeOperacion": (
                f"Vehículo registrado. "
                f"Ubicación: Piso {resultado['piso']} — Puesto {resultado['numero']}"
            )
        }

    # ── Comando: registrarSalida ──────────────────────────────

    def registrarSalida(self, placa):
        """RF10–RF12, RF21: orquesta la salida de un vehículo."""
        resultado = self._servicio.registrar_salida(placa)
        return {
            "ok": True,
            "mensajeOperacion": (
                f"Salida registrada. "
                f"Se liberó Piso {resultado['piso']} — Puesto {resultado['numero']}"
            )
        }

    # ── Comando: cambiarEstrategia ────────────────────────────

    def cambiarEstrategia(self, nombre):
        """RF9: cambia la estrategia y notifica el resultado a la Vista."""
        self._servicio.cambiar_estrategia(nombre)
        labels = {
            "tipo":  "Por tipo de vehículo: carros en pisos 1-2, motos en piso 3.",
            "libre": "Primer puesto libre: sin distinción por tipo."
        }
        return {
            "ok": True,
            "mensajeOperacion": labels.get(nombre, "Estrategia actualizada."),
            "estrategiaActual": nombre
        }

    # ── Comando: buscarVehiculo ───────────────────────────────

    def buscarVehiculo(self, placa):
        """RF13–RF15: busca un vehículo y retorna su ubicación."""
        resultado = self._servicio.buscar_vehiculo(placa)
        return {
            "ok": True,
            "mensajeOperacion": (
                f"{resultado['tipo']} · {placa.upper()} → "
                f"Piso {resultado['piso']}, Puesto {resultado['numero']}"
            )
        }


# ── LoginViewModel ────────────────────────────────────────────

class LoginViewModel:
    """ViewModel para autenticación y registro de usuarios."""

    def __init__(self, servicio_auth: ServicioAutenticacion):
        self._servicio_auth  = servicio_auth
        self._usuario_actual = None

    def registrar(self, usuario, email, contrasena, contrasena_confirm):
        try:
            id_nuevo = self._servicio_auth.registrar_usuario_con_confirmacion(
                usuario, email, contrasena, contrasena_confirm, rol="operador"
            )
            return {
                "ok": True,
                "mensajeOperacion": f"Usuario '{usuario}' registrado exitosamente.",
                "id_usuario": id_nuevo
            }
        except ValueError as e:
            return {"ok": False, "mensajeOperacion": str(e)}

    def autenticar(self, usuario, contrasena):
        try:
            usuario_obj = self._servicio_auth.autenticar(usuario, contrasena)
            if not usuario_obj:
                return {"ok": False, "mensajeOperacion": "Usuario o contraseña incorrectos."}
            self._usuario_actual = usuario_obj
            return {
                "ok": True,
                "mensajeOperacion": f"Bienvenido, {usuario}",
                "token":    f"token_{usuario_obj.id}_{usuario}",
                "usuario":  usuario_obj.to_dict(),
                "es_admin": usuario_obj.es_admin()
            }
        except ValueError as e:
            return {"ok": False, "mensajeOperacion": str(e)}

    def logout(self):
        usuario = self._usuario_actual.usuario if self._usuario_actual else "Usuario"
        self._usuario_actual = None
        return {"ok": True, "mensajeOperacion": f"Sesión de '{usuario}' cerrada."}

    def obtener_usuario_actual(self):
        return self._usuario_actual

    def esta_autenticado(self):
        return self._usuario_actual is not None
