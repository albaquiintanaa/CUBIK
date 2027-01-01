import pytest

from cubik.comun.estado import RESUELTO, desde_colores, esta_resuelto, validar_estado
from cubik.comun.giros import aplicar_secuencia


def test_resuelto():
    assert RESUELTO == "UUUUUUUUURRRRRRRRRFFFFFFFFFDDDDDDDDDLLLLLLLLLBBBBBBBBB"
    assert esta_resuelto(RESUELTO)
    assert not esta_resuelto(aplicar_secuencia(RESUELTO, "R"))


@pytest.mark.parametrize("estado", [
    None,
    "",
    RESUELTO[:-1],
    "X" + RESUELTO[1:],
    "R" + RESUELTO[1:],                                      # 8 U y 10 R
    RESUELTO[9:18] + RESUELTO[:9] + RESUELTO[18:],           # centros U y R cambiados
])
def test_estados_no_validos(estado):
    with pytest.raises(ValueError):
        validar_estado(estado)


@pytest.mark.parametrize("centros", ["wrgyob", "ybrwgo"])  # orden U R F D L B
def test_desde_colores_usa_los_centros(centros):
    estado = aplicar_secuencia(RESUELTO, "R U2 F' L D B2")
    colores = "".join(centros["URFDLB".index(cara)] for cara in estado)
    assert desde_colores(colores) == estado
    assert desde_colores(list(colores)) == estado


@pytest.mark.parametrize("colores", [
    "w" * 54,                                                # centros repetidos
    "w" * 53,
    "x" + "w" * 8 + "r" * 9 + "g" * 9 + "y" * 9 + "o" * 9 + "b" * 9,
    "r" + "w" * 8 + "r" * 9 + "g" * 9 + "y" * 9 + "o" * 9 + "b" * 9,  # un color mal leído
])
def test_colores_no_validos(colores):
    with pytest.raises(ValueError):
        desde_colores(colores)
