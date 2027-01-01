import random

import pytest

from cubik.comun.estado import RESUELTO, esta_resuelto
from cubik.comun.giros import GIROS, aplicar_giro, aplicar_secuencia, inverso

MEZCLADO = aplicar_secuencia(RESUELTO, "R U F' L2 D B'")


def test_giro_r_conocido():
    # Al girar R suben a U las pegatinas de F, a B las de U, a D las de B y a F las de D.
    assert aplicar_giro(RESUELTO, "R") == ("UUFUUFUUF" "RRRRRRRRR" "FFDFFDFFD"
                                           "DDBDDBDDB" "LLLLLLLLL" "UBBUBBUBB")


@pytest.mark.parametrize("giro", GIROS)
def test_inverso_deshace_el_giro(giro):
    assert aplicar_giro(MEZCLADO, giro) != MEZCLADO
    assert aplicar_secuencia(MEZCLADO, [giro, inverso(giro)]) == MEZCLADO


@pytest.mark.parametrize("cara", "URFDLB")
def test_dobles_y_cuatro_cuartos(cara):
    assert aplicar_giro(MEZCLADO, cara + "2") == aplicar_secuencia(MEZCLADO, [cara] * 2)
    assert aplicar_giro(MEZCLADO, cara + "'") == aplicar_secuencia(MEZCLADO, [cara] * 3)
    assert aplicar_secuencia(MEZCLADO, [cara] * 4) == MEZCLADO


def test_secuencias_conocidas():
    # R U R' U' vuelve al principio al repetirla 6 veces, y no antes.
    veces = [n for n in range(1, 7) if esta_resuelto(aplicar_secuencia(RESUELTO, "R U R' U' " * n))]
    assert veces == [6]
    assert aplicar_secuencia(MEZCLADO, "") == MEZCLADO


def test_deshacer_una_mezcla():
    mezcla = random.Random(0).choices(GIROS, k=50)
    estado = aplicar_secuencia(RESUELTO, mezcla)
    assert esta_resuelto(aplicar_secuencia(estado, [inverso(g) for g in reversed(mezcla)]))


@pytest.mark.parametrize("giro", ["", "X", "r", "R3", "R''", "R2'", None])
def test_giros_no_validos(giro):
    with pytest.raises(ValueError):
        aplicar_giro(RESUELTO, giro)
    with pytest.raises(ValueError):
        inverso(giro)
