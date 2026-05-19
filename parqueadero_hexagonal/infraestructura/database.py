# =============================================================
# INFRAESTRUCTURA / BASE DE DATOS — SQLite
# Detalle de infraestructura: configuración y conexión a SQLite.
# El dominio y la aplicación no importan este módulo directamente;
# solo lo usan los adaptadores (repositorios concretos).
#
# Tablas: usuarios, vehiculos, puestos, pisos,
#         entradas_salidas, historial_estrategias
# RF28: persistencia de datos entre sesiones
# =============================================================

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "parqueadero.db")


def get_connection():
    """Retorna una conexión a la base de datos con row_factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def inicializar_db():
    """
    Crea todas las tablas si no existen e inserta los pisos
    y puestos iniciales (3 pisos × 5 puestos = 15 puestos).
    """
    conn = get_connection()
    cur  = conn.cursor()

    # ── Tabla: pisos ──────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS pisos (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            numero_piso   INTEGER NOT NULL UNIQUE,
            total_puestos INTEGER NOT NULL DEFAULT 5
        )
    """)

    # ── Tabla: vehiculos ──────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS vehiculos (
            id            INTEGER  PRIMARY KEY AUTOINCREMENT,
            placa         TEXT     NOT NULL UNIQUE,
            tipo          TEXT     NOT NULL CHECK(tipo IN ('Carro', 'Moto')),
            fecha_entrada DATETIME DEFAULT CURRENT_TIMESTAMP,
            id_puesto     INTEGER  REFERENCES puestos(id)
        )
    """)

    # ── Tabla: puestos ────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS puestos (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            piso        INTEGER NOT NULL,
            numero      INTEGER NOT NULL,
            estado      TEXT    NOT NULL DEFAULT 'Libre'
                        CHECK(estado IN ('Libre', 'Ocupado')),
            id_vehiculo INTEGER REFERENCES vehiculos(id),
            UNIQUE(piso, numero)
        )
    """)

    # ── Tabla: entradas_salidas ───────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS entradas_salidas (
            id            INTEGER  PRIMARY KEY AUTOINCREMENT,
            id_vehiculo   INTEGER  NOT NULL REFERENCES vehiculos(id),
            tipo          TEXT     NOT NULL CHECK(tipo IN ('Entrada', 'Salida')),
            fecha_hora    DATETIME DEFAULT CURRENT_TIMESTAMP,
            id_puesto     INTEGER  NOT NULL REFERENCES puestos(id),
            piso          INTEGER  NOT NULL,
            numero_puesto INTEGER  NOT NULL
        )
    """)

    # ── Tabla: historial_estrategias ──────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS historial_estrategias (
            id               INTEGER  PRIMARY KEY AUTOINCREMENT,
            estrategia_usada TEXT     NOT NULL
                             CHECK(estrategia_usada IN ('libre', 'tipo')),
            fecha_hora       DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ── Tabla: usuarios ───────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id             INTEGER  PRIMARY KEY AUTOINCREMENT,
            usuario        TEXT     NOT NULL UNIQUE,
            email          TEXT     NOT NULL UNIQUE,
            password_hash  TEXT     NOT NULL,
            rol            TEXT     NOT NULL DEFAULT 'operador'
                           CHECK(rol IN ('admin', 'operador')),
            activo         BOOLEAN  NOT NULL DEFAULT 1,
            fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ── Datos iniciales: 3 pisos ──────────────────────────────
    for n in range(1, 4):
        cur.execute(
            "INSERT OR IGNORE INTO pisos (numero_piso, total_puestos) VALUES (?, ?)",
            (n, 5)
        )

    # ── Datos iniciales: 15 puestos (3 × 5) ──────────────────
    for piso in range(1, 4):
        for numero in range(1, 6):
            cur.execute(
                "INSERT OR IGNORE INTO puestos (piso, numero, estado) VALUES (?, ?, 'Libre')",
                (piso, numero)
            )

    conn.commit()
    conn.close()
    print("  Base de datos lista en:", DB_PATH)
