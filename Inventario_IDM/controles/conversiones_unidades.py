
import math


def validar_compatibilidad_unidades(
    magnitud_origen,
    factor_origen,
    magnitud_destino,
    factor_destino
):
    if magnitud_origen is None or magnitud_destino is None:
        raise ValueError(
            "Una o ambas unidades no tienen una magnitud definida."
        )

    if magnitud_origen != magnitud_destino:
        raise ValueError(
            "No es posible convertir unidades de magnitudes diferentes."
        )

    try:
        factor_origen = float(factor_origen)
        factor_destino = float(factor_destino)
    except (TypeError, ValueError):
        raise ValueError(
            "Las unidades no tienen factores de conversión válidos."
        )

    if (
        not math.isfinite(factor_origen)
        or not math.isfinite(factor_destino)
        or factor_origen <= 0
        or factor_destino <= 0
    ):
        raise ValueError(
            "Los factores de conversión deben ser positivos y válidos."
        )

    return True


def convertir_cantidad(
    cantidad,
    magnitud_origen,
    factor_origen,
    magnitud_destino,
    factor_destino
):
    try:
        cantidad = float(cantidad)
    except (TypeError, ValueError):
        raise ValueError("La cantidad debe ser numérica.")

    if not math.isfinite(cantidad) or cantidad <= 0:
        raise ValueError("La cantidad debe ser mayor que cero.")

    validar_compatibilidad_unidades(
        magnitud_origen,
        factor_origen,
        magnitud_destino,
        factor_destino
    )

    factor_origen = float(factor_origen)
    factor_destino = float(factor_destino)

    return (cantidad * factor_origen) / factor_destino
