# 🅿️ Sistema de Gestión de Parqueadero
### Arquitectura Hexagonal (Ports and Adapters) + MVVM

> Proyecto universitario — Arquitectura de Sistemas de Software  
> Refactorización progresiva desde MVVM puro hacia arquitectura hexagonal, conservando todos los patrones de diseño originales.

---

##  ¿Qué hace este proyecto?

Sistema web para administrar el ingreso, permanencia y salida de vehículos en un parqueadero de múltiples pisos. Resuelve el problema de llevar el control manualmente, eliminando errores en la asignación de puestos y pérdida de trazabilidad de movimientos.

**Funcionalidades:**
-  Registrar entrada de carros y motos con validación de placa colombiana (`ABC123` / `ABC12A`)
-  Asignación automática de puestos con estrategia configurable
-  Registrar salida y liberar el puesto automáticamente
-  Buscar un vehículo por placa y conocer su ubicación exacta
-  Ver el estado de ocupación en tiempo real (por piso y puesto)
-  Historial de entradas y salidas con fecha y hora
-  Autenticación de usuarios con roles (administrador / operador)
-  Cambio de estrategia de asignación en tiempo de ejecución (sin reiniciar)

---

##  Arquitectura

El proyecto implementa **Arquitectura Hexagonal (Ports and Adapters)** con **MVVM** en la capa de presentación.

```
┌─────────────────────────────────────────────────────────────────┐
│  PRESENTACIÓN  (MVVM)                                           │
│  index.html · viewmodel.js · Flask (app.py) · ViewModel         │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  APLICACIÓN                                               │  │
│  │  SistemaParqueaderoService (Facade) · Casos de uso        │  │
│  │                                                           │  │
│  │  ┌─────────────────────────────────────────────────────┐  │  │
│  │  │  DOMINIO  (sin imports externos)                    │  │  │
│  │  │  Entidades · Estrategias · Puertos (ABC)            │  │  │
│  │  └─────────────────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                 │
│  INFRAESTRUCTURA                                                │
│  RepositoriosSQLite · database.py · SQLite                      │
└─────────────────────────────────────────────────────────────────┘

Regla de oro: las dependencias apuntan siempre hacia el dominio.
El dominio no importa nada externo.
```

---

##  Estructura del proyecto

```
parqueadero_hexagonal/
│
├── dominio/                        # Núcleo — sin imports externos
│   ├── entidades/entidades.py      # Vehiculo, Carro, Moto, Puesto, Movimiento, Usuario
│   ├── estrategias/estrategias.py  # Strategy: asignación de puestos + validación de placas
│   └── puertos/repositorios.py     # Interfaces abstractas (puertos de salida)
│
├── aplicacion/                     # Casos de uso — orquestación
│   ├── servicios.py                # SistemaParqueaderoService (Facade)
│   └── casos_de_uso/
│       ├── registrar_entrada.py
│       ├── registrar_salida.py
│       ├── buscar_vehiculo.py
│       ├── cambiar_estrategia.py
│       └── autenticar_usuario.py
│
├── infraestructura/                # Adaptadores de salida — detalles técnicos
│   ├── database.py                 # Conexión SQLite
│   └── repositorios/
│       ├── vehiculo_repo_sqlite.py
│       ├── puesto_repo_sqlite.py
│       ├── movimiento_repo_sqlite.py
│       └── usuario_repo_sqlite.py
│
├── presentacion/                   # Adaptadores de entrada + MVVM
│   ├── viewmodel/viewmodel.py      # ParqueaderoViewModel, LoginViewModel
│   ├── http/app.py                 # Flask routes (adaptador HTTP)
│   └── vista/                      # HTML + CSS + JS
│
├── contenedor.py                   # Inyección de dependencias
├── main.py                         # Punto de entrada
└── seed.py                         # Datos iniciales
```

---

##  Patrones de diseño aplicados

| Patrón | Dónde | Para qué |
|---|---|---|
| **Strategy** | `dominio/estrategias/` | Cambiar el algoritmo de asignación de puestos en tiempo de ejecución sin modificar el código que lo usa |
| **Factory Method** | `dominio/entidades/` | Crear vehículos (`Carro`, `Moto`) sin acoplar la creación al tipo concreto |
| **Facade** | `aplicacion/servicios.py` | Un único punto de entrada al sistema para la capa de presentación |
| **Repository** | `dominio/puertos/` + `infraestructura/repositorios/` | Aislar el acceso a datos detrás de interfaces, sin que el dominio sepa que existe SQLite |
| **MVVM** | `presentacion/` | Separar la interfaz visual de la lógica de presentación |

---

##  Principios SOLID

| Principio | Aplicación en el proyecto |
|---|---|
| **S** — Single Responsibility | Cada caso de uso hace una sola operación (`RegistrarEntradaUseCase`, `BuscarVehiculoUseCase`…) |
| **O** — Open/Closed | Nueva estrategia de asignación = nueva clase, sin modificar el código existente |
| **L** — Liskov Substitution | `Carro` y `Moto` son intercambiables por `Vehiculo` |
| **I** — Interface Segregation | Cada puerto define solo los métodos que necesita (`IVehiculoRepositorio`, `IPuestoRepositorio`…) |
| **D** — Dependency Inversion | Los casos de uso reciben repositorios por constructor, nunca los crean internamente |

---

##  Stack tecnológico

| | Tecnología |
|---|---|
| **Backend** | Python 3.10+ |
| **Framework web** | Flask 3.x + Flask-CORS |
| **Base de datos** | SQLite 3 (archivo `parqueadero.db`) |
| **Frontend** | HTML5 + CSS3 + JavaScript vanilla |
| **Seguridad** | SHA-256 (hashlib) para contraseñas |
| **Control de versiones** | Git + GitHub |

---

##  Cómo ejecutarlo

```bash
# 1. Clonar el repositorio
git clone https://github.com/Alejito043/Parqueadero-Hexagonal.git
cd Parqueadero-Hexagonal/parqueadero_hexagonal

# 2. Instalar dependencias
pip install flask flask-cors

# 3. (Opcional) Cargar datos de prueba
python seed.py

# 4. Ejecutar
python main.py
```

El servidor queda disponible en `http://localhost:5000`

---

##  Flujo de una operación

Así viaja una petición de **registrar entrada** por todas las capas:

```
Usuario (clic en el botón)
  → Vista: fetch POST /entrada {placa, tipo}
  → Flask app.py: extrae datos y llama al ViewModel
  → ParqueaderoViewModel: llama al Facade
  → SistemaParqueaderoService: delega al caso de uso
  → RegistrarEntradaUseCase: valida placa · verifica disponibilidad ·
                              crea vehículo (Factory Method) ·
                              asigna puesto (Strategy) ·
                              persiste mediante puertos
  → VehiculoRepositorioSQLite: ejecuta SQL sobre parqueadero.db
  ← Respuesta sube por la misma cadena hasta el navegador
```

---

##  Decisión de diseño clave

El mayor cambio respecto a la versión MVVM original fue la **inversión de dependencias**:

```python
#  Antes — el servicio crea su propia dependencia (acoplamiento fuerte)
class VehiculoService:
    def __init__(self):
        self.repo = VehiculoRepository()  # atado a SQLite para siempre

#  Después — el caso de uso recibe la dependencia por constructor
class RegistrarEntradaUseCase:
    def __init__(self, vehiculo_repo: IVehiculoRepositorio, ...):
        self._vehiculo_repo = vehiculo_repo  # no sabe si es SQLite o memoria
```

Este cambio hace que migrar de SQLite a cualquier otra base de datos solo requiera crear un nuevo adaptador, sin tocar el dominio ni los casos de uso.

---

##  Contexto académico

Proyecto desarrollado para la asignatura **Arquitectura de Sistemas de Software**.  
Demuestra la aplicación práctica de:
- Arquitectura hexagonal (Ports and Adapters)
- Patrón MVVM en la capa de presentación
- Patrones de diseño GoF (Strategy, Factory Method, Facade, Repository)
- Principios SOLID con énfasis en la inversión de dependencias
- API REST con Flask y comunicación JSON entre frontend y backend
