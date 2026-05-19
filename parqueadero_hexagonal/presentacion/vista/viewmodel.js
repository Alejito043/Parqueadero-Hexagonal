// =============================================================
// VIEWMODEL.JS — ViewModel del lado del cliente
// Implementado en JavaScript (ES6).
// Se comunica con el backend via fetch() y notifica a la
// Vista actualizando el DOM (Data Binding manual).
// =============================================================

const API = "http://localhost:5000";

const ParqueaderoViewModel = {

  // ── Estado interno (propiedades expuestas a la Vista) ──────
  state: {
    totalCupos:           0,
    cuposOcupados:        0,
    cuposLibres:          0,
    porcentajeOcupacion:  0,
    matrizPuestos:        {},     // { "1": [...], "2": [...], "3": [...] }
    historialMovimientos: [],
    mensajeOperacion:     "",
    estrategiaActual:     "tipo",
    apiConectada:         false,
  },

  // ── Notificación de cambios (Data Binding) ─────────────────
  // Cada vez que cambia el state, la Vista se re-renderiza.
  _notificar() {
    Vista.render(this.state);
  },

  // ── Helper: llamadas HTTP ──────────────────────────────────
  async _fetch(path, options = {}) {
    const res = await fetch(API + path, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    return res.json();
  },

  // ── Comando: cargarEstado ──────────────────────────────────
  // RF16–RF22: sincroniza el state con el backend
  async cargarEstado() {
    try {
      const data = await this._fetch("/estado");
      if (!data.ok) return;
      Object.assign(this.state, {
        totalCupos:           data.totalCupos,
        cuposOcupados:        data.cuposOcupados,
        cuposLibres:          data.cuposLibres,
        porcentajeOcupacion:  data.porcentajeOcupacion,
        matrizPuestos:        data.matrizPuestos,
        historialMovimientos: data.historialMovimientos,
        estrategiaActual:     data.estrategiaActual,
        apiConectada:         true,
      });
    } catch {
      this.state.apiConectada = false;
    }
    this._notificar();
  },

  // ── Comando: registrarEntrada ──────────────────────────────
  // RF1–RF7, RF21, RF27
  async registrarEntrada(placa, tipo) {
    try {
      const data = await this._fetch("/entrada", {
        method: "POST",
        body: JSON.stringify({ placa, tipo }),
      });
      this.state.mensajeOperacion = data.mensajeOperacion;
      if (data.ok) await this.cargarEstado();
      else this._notificar();
      return data.ok;
    } catch {
      this.state.mensajeOperacion = "No se pudo conectar con el servidor.";
      this._notificar();
      return false;
    }
  },

  // ── Comando: registrarSalida ───────────────────────────────
  // RF10–RF12, RF21
  async registrarSalida(placa) {
    try {
      const data = await this._fetch("/salida", {
        method: "POST",
        body: JSON.stringify({ placa }),
      });
      this.state.mensajeOperacion = data.mensajeOperacion;
      if (data.ok) await this.cargarEstado();
      else this._notificar();
      return data.ok;
    } catch {
      this.state.mensajeOperacion = "No se pudo conectar con el servidor.";
      this._notificar();
      return false;
    }
  },

  // ── Comando: buscarVehiculo ────────────────────────────────
  // RF13–RF15
  async buscarVehiculo(placa) {
    try {
      const data = await this._fetch(`/buscar/${placa}`);
      this.state.mensajeOperacion = data.mensajeOperacion;
      this._notificar();
      return data.ok;
    } catch {
      this.state.mensajeOperacion = "No se pudo conectar con el servidor.";
      this._notificar();
      return false;
    }
  },

  // ── Comando: cambiarEstrategia ─────────────────────────────
  // RF9
  async cambiarEstrategia(nombre) {
    try {
      const data = await this._fetch("/estrategia", {
        method: "POST",
        body: JSON.stringify({ estrategia: nombre }),
      });
      this.state.mensajeOperacion = data.mensajeOperacion;
      if (data.ok) this.state.estrategiaActual = data.estrategiaActual;
      this._notificar();
      return data.ok;
    } catch {
      this.state.mensajeOperacion = "No se pudo conectar con el servidor.";
      this._notificar();
      return false;
    }
  },
};
