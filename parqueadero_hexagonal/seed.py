#!/usr/bin/env python
# =============================================================
# Script de inicialización - Crea un usuario de prueba
# Ejecutar: python seed.py
# =============================================================

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database import inicializar_db
from modelo.servicios.servicios import ServicioAutenticacion

# Inicializar BD
print("Inicializando base de datos...")
inicializar_db()

# Crear servicio de autenticación
auth_service = ServicioAutenticacion()

# Crear usuario de prueba
usuarios_prueba = [
    {"usuario": "admin", "email": "admin@parqueadero.com", "contrasena": "admin123", "rol": "admin"},
    {"usuario": "operador", "email": "operador@parqueadero.com", "contrasena": "operador123", "rol": "operador"},
]

print("\nCreando usuarios de prueba:")
for usuario_data in usuarios_prueba:
    try:
        id_nuevo = auth_service.registrar_usuario(
            usuario_data["usuario"],
            usuario_data["email"],
            usuario_data["contrasena"],
            usuario_data["rol"]
        )
        print(f"  ✅ Usuario '{usuario_data['usuario']}' creado (ID: {id_nuevo})")
    except ValueError as e:
        print(f"  ⚠️  Usuario '{usuario_data['usuario']}': {e}")

print("\n" + "="*50)
print("Credenciales de prueba:")
print("="*50)
print("Usuario: admin")
print("Contraseña: admin123")
print("")
print("Usuario: operador")
print("Contraseña: operador123")
print("="*50)
