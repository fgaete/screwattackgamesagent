"""Herramientas del agente. Por ahora con datos simulados."""

PRECIOS_SIMULADOS = {
    ("super mario world", "snes"): {"min": 18000, "max": 30000},
    ("sonic the hedgehog", "mega drive"): {"min": 10000, "max": 18000},
}


def buscar_precio(titulo: str, plataforma: str) -> dict:
    """Devuelve el rango de precios de referencia en CLP."""
    rango = PRECIOS_SIMULADOS.get((titulo.strip().lower(), plataforma.strip().lower()))
    if rango is None:
        return {"encontrado": False}
    return {"encontrado": True, "moneda": "CLP", **rango}
