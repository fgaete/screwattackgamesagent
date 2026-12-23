"""Prueba el ciclo con un modelo simulado: no gasta API."""
import sys
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from agent import ejecutar, validar  # noqa: E402


class ClienteFalso:
    def __init__(self, turnos):
        self.turnos = iter(turnos)
        self.messages = self

    def create(self, **_):
        return NS(content=[next(self.turnos)])


def llamada(nombre, datos):
    return NS(type="tool_use", id=nombre, name=nombre, input=datos)


def test_corrige_un_precio_fuera_de_rango():
    base = {"titulo": "Super Mario World SNES", "descripcion": "Cartucho sin caja"}
    cliente = ClienteFalso([
        llamada("buscar_precio", {"titulo": "Super Mario World", "plataforma": "SNES"}),
        llamada("entregar_publicacion", {**base, "precio_clp": 90000}),
        llamada("entregar_publicacion", {**base, "precio_clp": 22000}),
    ])
    assert ejecutar("x", cliente)["precio_clp"] == 22000


def test_no_acepta_precio_sin_referencia():
    publicacion = {"titulo": "a", "descripcion": "b", "precio_clp": 5000}
    assert validar(publicacion, {"encontrado": False})
