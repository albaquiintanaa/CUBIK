import random

import pytest

from cubik.comun.estado import RESUELTO, esta_resuelto, validar_estado
from cubik.comun.giros import GIROS, aplicar_secuencia
from cubik.comun.solucion import resolver


def test_cubo_resuelto_no_necesita_giros():
    assert resolver(RESUELTO) == []


@pytest.mark.parametrize("semilla", range(20))
def test_resuelve_mezclas(semilla):
    # kociemba no usa nuestros giros: si la solución funciona, los dos entienden lo mismo.
    estado = aplicar_secuencia(RESUELTO, random.Random(semilla).choices(GIROS, k=30))
    solucion = resolver(estado)
    assert set(solucion) <= set(GIROS)
    assert esta_resuelto(aplicar_secuencia(estado, solucion))


def test_cubo_imposible():
    # Esquina URF girada sobre sí misma: pasa la validación básica, pero no tiene solución.
    pegatinas = list(RESUELTO)
    pegatinas[8], pegatinas[9], pegatinas[20] = "F", "U", "R"
    estado = "".join(pegatinas)
    validar_estado(estado)
    with pytest.raises(ValueError, match="imposible"):
        resolver(estado)
