# =============================================================
# PRESENTACIÓN / ADAPTADOR HTTP — Flask
# Punto de entrada HTTP. Los endpoints son delgados:
# solo reciben la petición y delegan al ViewModel.
# No contienen lógica de negocio.
# =============================================================

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from flask import Flask, jsonify, request
from flask_cors import CORS

from contenedor import viewmodel, login_viewmodel

app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(__file__), "..", "vista"),
    static_folder=os.path.join(os.path.dirname(__file__), "..", "..", "style")
)
CORS(app)


# ── Helpers ───────────────────────────────────────────────────

def respuesta_error(mensaje, codigo=400):
    return jsonify({"ok": False, "mensajeOperacion": mensaje}), codigo

def respuesta_ok(datos):
    return jsonify({"ok": True, **datos}), 200


# ── Endpoints de parqueadero ──────────────────────────────────

@app.route("/estado", methods=["GET"])
def estado():
    """RF16–RF22: estado completo del parqueadero."""
    try:
        return respuesta_ok(viewmodel.cargarEstado())
    except Exception as e:
        return respuesta_error(str(e), 500)


@app.route("/entrada", methods=["POST"])
def entrada():
    """RF1–RF7, RF21, RF27: registra la entrada de un vehículo."""
    data  = request.get_json() or {}
    placa = data.get("placa", "")
    tipo  = data.get("tipo", "")
    try:
        return respuesta_ok(viewmodel.registrarEntrada(placa, tipo))
    except ValueError as e:
        return respuesta_error(str(e))
    except Exception as e:
        return respuesta_error(f"Error inesperado: {e}", 500)


@app.route("/salida", methods=["POST"])
def salida():
    """RF10–RF12, RF21: registra la salida de un vehículo."""
    data  = request.get_json() or {}
    placa = data.get("placa", "")
    try:
        return respuesta_ok(viewmodel.registrarSalida(placa))
    except ValueError as e:
        return respuesta_error(str(e))
    except Exception as e:
        return respuesta_error(f"Error inesperado: {e}", 500)


@app.route("/buscar/<placa>", methods=["GET"])
def buscar(placa):
    """RF13–RF15: busca un vehículo por su placa."""
    try:
        return respuesta_ok(viewmodel.buscarVehiculo(placa))
    except ValueError as e:
        return respuesta_error(str(e), 404)
    except Exception as e:
        return respuesta_error(f"Error inesperado: {e}", 500)


@app.route("/estrategia", methods=["POST"])
def estrategia():
    """RF9: cambia la estrategia de asignación en tiempo de ejecución."""
    data   = request.get_json() or {}
    nombre = data.get("estrategia", "tipo")
    try:
        return respuesta_ok(viewmodel.cambiarEstrategia(nombre))
    except Exception as e:
        return respuesta_error(str(e), 500)


# ── Endpoints de autenticación ────────────────────────────────

@app.route("/api/auth/registro", methods=["POST"])
def registro():
    data = request.get_json() or {}
    try:
        resultado = login_viewmodel.registrar(
            data.get("usuario", ""),
            data.get("email", ""),
            data.get("contrasena", ""),
            data.get("contrasena_confirm", "")
        )
        return respuesta_ok(resultado) if resultado["ok"] else respuesta_error(resultado["mensajeOperacion"])
    except Exception as e:
        return respuesta_error(f"Error inesperado: {e}", 500)


@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    try:
        resultado = login_viewmodel.autenticar(
            data.get("usuario", ""),
            data.get("contrasena", "")
        )
        return respuesta_ok(resultado) if resultado["ok"] else respuesta_error(resultado["mensajeOperacion"])
    except Exception as e:
        return respuesta_error(f"Error inesperado: {e}", 500)


@app.route("/api/auth/logout", methods=["POST"])
def logout():
    try:
        return respuesta_ok(login_viewmodel.logout())
    except Exception as e:
        return respuesta_error(f"Error inesperado: {e}", 500)


@app.route("/api/auth/me", methods=["GET"])
def obtener_usuario_actual():
    try:
        usuario = login_viewmodel.obtener_usuario_actual()
        if usuario:
            return respuesta_ok({"usuario": usuario.to_dict(), "autenticado": True})
        return respuesta_ok({"usuario": None, "autenticado": False})
    except Exception as e:
        return respuesta_error(f"Error inesperado: {e}", 500)


# ── Arranque ──────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 50)
    print("  Parqueadero Hexagonal — API corriendo en:")
    print("  http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, port=5000)
