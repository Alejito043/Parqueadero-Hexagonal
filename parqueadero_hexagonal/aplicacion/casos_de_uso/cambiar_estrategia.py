# =============================================================
# APLICACIÓN / CASO DE USO: Cambiar Estrategia
# RF9: cambia la estrategia de asignación en tiempo de ejecución
# =============================================================

from dominio.estrategias.estrategias import EstrategiaPorTipo, EstrategiaPrimerPuestoLibre


class CambiarEstrategiaUseCase:
    """
    Caso de uso: cambiar la estrategia de asignación de puestos.
    Retorna la nueva estrategia instanciada y su nombre.
    """

    ESTRATEGIAS = {
        "tipo":  EstrategiaPorTipo,
        "libre": EstrategiaPrimerPuestoLibre,
    }

    def ejecutar(self, nombre: str):
        """
        Retorna (instancia_estrategia, nombre_normalizado).
        Si el nombre no es válido, retorna la estrategia por defecto (tipo).
        """
        nombre = nombre if nombre in self.ESTRATEGIAS else "tipo"
        return self.ESTRATEGIAS[nombre](), nombre
