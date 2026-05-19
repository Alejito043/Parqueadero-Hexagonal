/**
 * login.js - Lógica del formulario de autenticación
 * Maneja login, registro y navegación entre vistas
 */

// Configuración
const API_BASE = "http://localhost:5000";
const AUTH_ENDPOINTS = {
    login: `${API_BASE}/api/auth/login`,
    registro: `${API_BASE}/api/auth/registro`,
    logout: `${API_BASE}/api/auth/logout`,
    me: `${API_BASE}/api/auth/me`
};

// ── Variables globales ────────────────────────────────────────

let tabActual = "login";
const formLogin = document.getElementById("form-login");
const formRegistro = document.getElementById("form-registro");
const mensajeDiv = document.getElementById("mensaje");
const botonesTabs = document.querySelectorAll(".tab-button");

// ── Listeners: Cambio de tabs ─────────────────────────────────

botonesTabs.forEach(boton => {
    boton.addEventListener("click", cambiarTab);
});

function cambiarTab(evento) {
    const tabNueva = evento.target.dataset.tab;
    if (tabNueva === tabActual) return;

    // Actualizar botones
    botonesTabs.forEach(b => b.classList.remove("active"));
    evento.target.classList.add("active");

    // Actualizar formularios
    document.querySelectorAll(".form-container").forEach(form => {
        form.classList.remove("active");
    });
    document.getElementById(`form-${tabNueva}`).classList.add("active");

    // Limpiar mensajes
    limpiarMensaje();
    tabActual = tabNueva;
}

// ── Listeners: Formularios ────────────────────────────────────

formLogin.addEventListener("submit", manejarLogin);
formRegistro.addEventListener("submit", manejarRegistro);

// ── Funciones: Utilidades ────────────────────────────────────

function mostrarMensaje(texto, tipo = "success") {
    mensajeDiv.className = `message ${tipo}`;
    mensajeDiv.textContent = texto;
}

function limpiarMensaje() {
    mensajeDiv.className = "message";
    mensajeDiv.textContent = "";
}

function mostrarCarga(selectorId, mostrar = true) {
    const elemento = document.getElementById(selectorId);
    if (elemento) {
        elemento.classList.toggle("active", mostrar);
    }
}

// ── Funciones: Autenticación ────────────────────────────────

async function manejarLogin(evento) {
    evento.preventDefault();

    const usuario = document.getElementById("login-usuario").value.trim();
    const contrasena = document.getElementById("login-contrasena").value;

    if (!usuario || !contrasena) {
        mostrarMensaje("Por favor completa todos los campos.", "error");
        return;
    }

    mostrarCarga("loading-login", true);
    limpiarMensaje();

    try {
        const respuesta = await fetch(AUTH_ENDPOINTS.login, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ usuario, contrasena })
        });

        const datos = await respuesta.json();

        if (datos.ok) {
            mostrarMensaje(`✅ ${datos.mensajeOperacion}`, "success");
            
            // Guardar token y usuario en localStorage
            localStorage.setItem("token", datos.token);
            localStorage.setItem("usuario", JSON.stringify(datos.usuario));

            // Redirigir inmediatamente al dashboard
            window.location.href = "index.html";
        } else {
            mostrarMensaje(`❌ ${datos.mensajeOperacion}`, "error");
        }
    } catch (error) {
        mostrarMensaje(`❌ Error de conexión: ${error.message}`, "error");
    } finally {
        mostrarCarga("loading-login", false);
    }
}

async function manejarRegistro(evento) {
    evento.preventDefault();

    const usuario = document.getElementById("registro-usuario").value.trim();
    const email = document.getElementById("registro-email").value.trim();
    const contrasena = document.getElementById("registro-contrasena").value;
    const contrasena_confirm = document.getElementById("registro-contrasena-confirm").value;

    // Validaciones
    if (!usuario || !email || !contrasena || !contrasena_confirm) {
        mostrarMensaje("Por favor completa todos los campos.", "error");
        return;
    }

    if (contrasena !== contrasena_confirm) {
        mostrarMensaje("Las contraseñas no coinciden.", "error");
        return;
    }

    if (contrasena.length < 6) {
        mostrarMensaje("La contraseña debe tener al menos 6 caracteres.", "error");
        return;
    }

    mostrarCarga("loading-registro", true);
    limpiarMensaje();

    try {
        const respuesta = await fetch(AUTH_ENDPOINTS.registro, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ usuario, email, contrasena, contrasena_confirm })
        });

        const datos = await respuesta.json();

        if (datos.ok) {
            mostrarMensaje(
                `✅ ${datos.mensajeOperacion} Cambiando a iniciar sesión...`,
                "success"
            );
            // Limpiar formulario
            formRegistro.reset();
            // Cambiar a pestaña de login después de 1.5 segundos
            setTimeout(() => {
                botonesTabs[0].click();
                // Limpiar campos de login
                document.getElementById("login-usuario").value = "";
                document.getElementById("login-contrasena").value = "";
            }, 1500);
        } else {
            mostrarMensaje(`❌ ${datos.mensajeOperacion}`, "error");
        }
    } catch (error) {
        mostrarMensaje(`❌ Error de conexión: ${error.message}`, "error");
    } finally {
        mostrarCarga("loading-registro", false);
    }
}

// ── Funciones: Verificación de sesión ────────────────────────

async function verificarSesion() {
    try {
        const respuesta = await fetch(AUTH_ENDPOINTS.me);
        const datos = await respuesta.json();
        return datos.autenticado;
    } catch (error) {
        console.error("Error al verificar sesión:", error);
        return false;
    }
}

async function logout() {
    try {
        await fetch(AUTH_ENDPOINTS.logout, { method: "POST" });
        localStorage.removeItem("token");
        localStorage.removeItem("usuario");
        window.location.href = "login.html";
    } catch (error) {
        console.error("Error al cerrar sesión:", error);
    }
}

// ── Inicialización ────────────────────────────────────────────

window.addEventListener("DOMContentLoaded", () => {
    // Verificar si ya hay usuario autenticado
    const token = localStorage.getItem("token");
    if (token) {
        // Redirigir al dashboard
        window.location.href = "index.html";
    }
});
