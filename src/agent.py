"""Día 1: ciclo de un agente sin framework (modelo -> herramienta -> modelo)."""
import json
import os
import sys

from tools import buscar_precio

MODELO = os.getenv("MODELO", "claude-haiku-5-5")
MAX_PASOS = 6

SISTEMA = (
    "Preparas publicaciones de videojuegos retro para ScrewAttack Games (Chile). "
    "Consulta buscar_precio antes de proponer un precio. No inventes el estado ni "
    "los accesorios del producto. Si no hay precio de referencia, usa null. "
    "Termina llamando a entregar_publicacion."
)

HERRAMIENTAS = [
    {
        "name": "buscar_precio",
        "description": "Rango de precios de referencia en CLP para un juego.",
        "input_schema": {
            "type": "object",
            "properties": {"titulo": {"type": "string"}, "plataforma": {"type": "string"}},
            "required": ["titulo", "plataforma"],
        },
    },
    {
        "name": "entregar_publicacion",
        "description": "Entrega la publicación final.",
        "input_schema": {
            "type": "object",
            "properties": {
                "titulo": {"type": "string"},
                "descripcion": {"type": "string"},
                "precio_clp": {"type": ["integer", "null"]},
            },
            "required": ["titulo", "descripcion", "precio_clp"],
        },
    },
]


def validar(publicacion: dict, rango: dict | None) -> list[str]:
    """Reglas en código: no se confía solo en el modelo."""
    errores = [f"falta {c}" for c in ("titulo", "descripcion") if not publicacion.get(c)]
    precio = publicacion.get("precio_clp")
    if precio is not None:
        if not rango or not rango.get("encontrado"):
            errores.append("hay precio sin referencia: usa null")
        elif not rango["min"] <= precio <= rango["max"]:
            errores.append(f"precio fuera de rango {rango['min']}-{rango['max']}")
    return errores


def ejecutar(producto: str, cliente) -> dict:
    mensajes = [{"role": "user", "content": producto}]
    rango = None

    for _ in range(MAX_PASOS):
        respuesta = cliente.messages.create(
            model=MODELO, max_tokens=2000, system=SISTEMA,
            tools=HERRAMIENTAS, messages=mensajes,
        )
        mensajes.append({"role": "assistant", "content": respuesta.content})
        llamadas = [b for b in respuesta.content if b.type == "tool_use"]

        if not llamadas:
            mensajes.append({"role": "user", "content": "Usa entregar_publicacion."})
            continue

        resultados = []
        for llamada in llamadas:
            error = False
            if llamada.name == "buscar_precio":
                rango = buscar_precio(**llamada.input)
                salida = json.dumps(rango)
            elif llamada.name == "entregar_publicacion":
                errores = validar(llamada.input, rango)
                if not errores:
                    return llamada.input
                salida, error = "; ".join(errores), True
            else:
                salida, error = "herramienta desconocida", True
            resultados.append({
                "type": "tool_result", "tool_use_id": llamada.id,
                "content": salida, "is_error": error,
            })
        mensajes.append({"role": "user", "content": resultados})

    raise RuntimeError("El agente no terminó dentro del límite de pasos")


if __name__ == "__main__":
    import anthropic
    from dotenv import load_dotenv

    load_dotenv()
    producto = " ".join(sys.argv[1:]) or "Super Mario World SNES, sin caja"
    print(json.dumps(ejecutar(producto, anthropic.Anthropic()), indent=2, ensure_ascii=False))
