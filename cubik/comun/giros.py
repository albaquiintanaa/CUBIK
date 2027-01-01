"""
Giros en notación estándar: U R F D L B, con ' para el sentido contrario y 2 para media vuelta.

U es un cuarto de vuelta en el sentido de las agujas del reloj, mirando esa cara de frente.
Una secuencia puede ser un texto ("R U R'") o una lista (["R", "U", "R'"]).
"""
import numpy as np

from cubik.comun.estado import CARAS, validar_estado

GIROS = [cara + tipo for cara in CARAS for tipo in ("", "'", "2")]

# Ejes del cubo: X hacia R, Y hacia U, Z hacia F (los mismos que en pose.py).
NORMALES = {"U": (0, 1, 0), "R": (1, 0, 0), "F": (0, 0, 1),
            "D": (0, -1, 0), "L": (-1, 0, 0), "B": (0, 0, -1)}


def _posicion(cara, fila, col):
    """Pieza (x, y, z), con valores -1, 0 o 1, en la que está una pegatina."""
    return {"U": (col - 1, 1, fila - 1), "R": (1, 1 - fila, 1 - col),
            "F": (col - 1, 1 - fila, 1), "D": (col - 1, -1, 1 - fila),
            "L": (-1, 1 - fila, col - 1), "B": (1 - col, 1 - fila, -1)}[cara]


def _crear_permutaciones():
    """Para cada cuarto de vuelta, de qué posición viene la pegatina que acaba en cada sitio."""
    pegatinas = [(_posicion(cara, fila, col), NORMALES[cara])
                 for cara in CARAS for fila in range(3) for col in range(3)]
    indice = {pegatina: i for i, pegatina in enumerate(pegatinas)}
    permutaciones = {}
    for cara in CARAS:
        eje = np.array(NORMALES[cara])

        def girar(v):  # -90 grados alrededor del eje que sale de la cara
            return tuple(int(n) for n in eje * np.dot(eje, v) - np.cross(eje, v))

        origen = list(range(54))
        for i, (pieza, normal) in enumerate(pegatinas):
            if np.dot(eje, pieza) == 1:  # la pieza está en la capa que gira
                origen[indice[girar(pieza), girar(normal)]] = i
        permutaciones[cara] = origen
    return permutaciones


PERMUTACIONES = _crear_permutaciones()


def validar_giro(giro):
    if giro not in GIROS:
        raise ValueError(f"Giro no válido: {giro!r}.")


def inverso(giro):
    """Giro que deshace el indicado: R -> R', R' -> R, R2 -> R2."""
    validar_giro(giro)
    if giro.endswith("2"):
        return giro
    return giro[0] if giro.endswith("'") else giro + "'"


def aplicar_giro(estado, giro):
    """Devuelve el estado del cubo después del giro."""
    validar_estado(estado)
    validar_giro(giro)
    cuartos = {"": 1, "2": 2, "'": 3}[giro[1:]]
    for _ in range(cuartos):
        estado = "".join(estado[i] for i in PERMUTACIONES[giro[0]])
    return estado


def aplicar_secuencia(estado, secuencia):
    """Aplica varios giros seguidos."""
    validar_estado(estado)
    giros = secuencia.split() if isinstance(secuencia, str) else secuencia
    for giro in giros:
        estado = aplicar_giro(estado, giro)
    return estado
