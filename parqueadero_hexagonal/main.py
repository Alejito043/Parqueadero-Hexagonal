# =============================================================
# PUNTO DE ENTRADA PRINCIPAL
# Ejecutar: python main.py
# =============================================================

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from presentacion.http.app import app

if __name__ == "__main__":
    print("=" * 50)
    print("  Parqueadero Hexagonal")
    print("  http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, port=5000)
