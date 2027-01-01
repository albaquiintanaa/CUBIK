"""Solución del cubo con el algoritmo de dos fases de Kociemba."""
import kociemba

from cubik.comun.estado import esta_resuelto


def resolver(estado):
    """Devuelve la lista de giros que resuelve el cubo, vacía si ya está resuelto.

    Lanza ValueError si el estado no es válido o si el cubo es imposible.
    """
    # Con el cubo resuelto, kociemba devuelve giros que se anulan entre sí en vez de ninguno.
    if esta_resuelto(estado):
        return []
    try:
        return kociemba.solve(estado).split()
    except ValueError as error:
        raise ValueError("El cubo es imposible: revisa la lectura de los colores.") from error
