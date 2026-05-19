# =============================================================
# DOMINIO / ESTRATEGIAS
# PATRÓN STRATEGY — vive en el dominio porque es una
# política de negocio pura, no un detalle técnico.
#
# RF8: estrategia de asignación configurable
# RF9: intercambiable en tiempo de ejecución
# =============================================================

import re


class EstrategiaAsignacion:
    """Puerto interno / interfaz base para todas las estrategias de asignación."""
    def buscar_puesto(self, puestos, vehiculo):
        raise NotImplementedError


class EstrategiaPrimerPuestoLibre(EstrategiaAsignacion):
    """
    RF8: Asigna el primer puesto disponible sin importar el tipo
    de vehículo ni el piso.
    """
    def buscar_puesto(self, puestos, vehiculo):
        for puesto in puestos:
            if puesto.esta_libre():
                return puesto
        return None


class EstrategiaPorTipo(EstrategiaAsignacion):
    """
    RF8: Asigna puestos según el tipo de vehículo.
    - Carros → pisos 1 y 2 preferentemente
    - Motos  → piso 3 preferentemente
    Si no hay espacio en la zona preferida, busca en toda la lista.
    """
    def buscar_puesto(self, puestos, vehiculo):
        if vehiculo.tipo == "Carro":
            for puesto in puestos:
                if puesto.piso in [1, 2] and puesto.esta_libre():
                    return puesto
        elif vehiculo.tipo == "Moto":
            for puesto in puestos:
                if puesto.piso == 3 and puesto.esta_libre():
                    return puesto
        # Fallback: cualquier puesto libre
        for puesto in puestos:
            if puesto.esta_libre():
                return puesto
        return None


# ── Estrategia de Validación de Placa (Colombia) ──────────────

class EstrategiaValidacionPlaca:
    """
    Regla de negocio del dominio: valida el formato colombiano de placas.

    Formatos soportados:
      - CARRO: 3 letras + 3 números (ABC123, ABC-123)
      - MOTO:  3 letras + 2 números + 1 letra (ABC12A, ABC-12A)
    """

    PATRON_CARRO = re.compile(r"^[A-Z]{3}-?\d{3}$")
    PATRON_MOTO  = re.compile(r"^[A-Z]{3}-?\d{2}[A-Z]$")

    @staticmethod
    def validar(placa, tipo_vehiculo):
        """
        Valida una placa según el tipo de vehículo.
        Retorna la placa normalizada (sin guion).
        Levanta ValueError si el formato no es válido.
        """
        if not placa or not isinstance(placa, str):
            raise ValueError("La placa no puede estar vacía.")

        placa = placa.upper().strip()

        if tipo_vehiculo == "Carro":
            patron = EstrategiaValidacionPlaca.PATRON_CARRO
            formato_esperado = "3 letras + 3 números (ej: ABC123 o ABC-123)"
        elif tipo_vehiculo == "Moto":
            patron = EstrategiaValidacionPlaca.PATRON_MOTO
            formato_esperado = "3 letras + 2 números + 1 letra (ej: ABC12A o ABC-12A)"
        else:
            raise ValueError(f"Tipo de vehículo no válido: {tipo_vehiculo}")

        if not patron.match(placa):
            raise ValueError(
                f"Formato de placa inválido: '{placa}' para {tipo_vehiculo}. "
                f"Debe ser: {formato_esperado}"
            )

        return placa.replace("-", "")

    @staticmethod
    def es_valida(placa, tipo_vehiculo):
        """Retorna True si la placa es válida para el tipo, False en caso contrario."""
        try:
            EstrategiaValidacionPlaca.validar(placa, tipo_vehiculo)
            return True
        except ValueError:
            return False

    @staticmethod
    def validar_flexible(placa):
        """
        Valida sin importar el tipo. Acepta ABC123 (carro) o ABC12A (moto).
        Retorna la placa normalizada.
        """
        if not placa or not isinstance(placa, str):
            raise ValueError("La placa no puede estar vacía.")

        placa = placa.upper().strip()

        if not (EstrategiaValidacionPlaca.PATRON_CARRO.match(placa) or
                EstrategiaValidacionPlaca.PATRON_MOTO.match(placa)):
            raise ValueError(
                f"Formato de placa inválido: '{placa}'. "
                "Debe ser formato colombiano: ABC123 (carro) o ABC12A (moto)."
            )

        return placa.replace("-", "")
