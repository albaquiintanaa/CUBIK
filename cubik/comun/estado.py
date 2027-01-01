"""
Estado del cubo: 54 letras con las caras en el orden U R F D L B (formato de kociemba).

Cada letra dice a qué cara pertenece el color de esa pegatina, no el color en sí. Dentro de cada
cara, las 9 pegatinas van por filas, de izquierda a derecha y de arriba abajo. El desplegable y la
forma de mirar cada cara están en docs/formato_comun.md.
"""
CARAS = "URFDLB"
COLORES = "wyrogb"  # blanco, amarillo, rojo, naranja, verde, azul
CENTROS = range(4, 54, 9)  # posición del centro de cada cara
RESUELTO = "".join(cara * 9 for cara in CARAS)


def validar_estado(estado):
    """Lanza ValueError si el estado no tiene 54 letras, 9 por cara y los centros en su sitio.

    Es una validación básica: un cubo imposible (por ejemplo, con una esquina girada) puede
    pasarla. Eso lo detecta kociemba al resolver.
    """
    if not isinstance(estado, str) or len(estado) != 54:
        raise ValueError("El estado debe ser un texto de 54 letras.")
    if set(estado) - set(CARAS):
        raise ValueError(f"El estado solo puede tener las letras {CARAS}.")
    centros = "".join(estado[i] for i in CENTROS)
    if centros != CARAS:
        raise ValueError(f"Los centros deben ser {CARAS} y son {centros}.")
    for cara in CARAS:
        if estado.count(cara) != 9:
            raise ValueError(f"Debe haber 9 pegatinas {cara} y hay {estado.count(cara)}.")


def esta_resuelto(estado):
    """True si todas las caras tienen un solo color."""
    validar_estado(estado)
    return estado == RESUELTO


def desde_colores(colores):
    """Convierte 54 colores (w y r o g b), en el mismo orden que el estado, a letras de cara.

    El color de cada centro indica la cara, así que sirve para cualquier orientación del cubo.
    """
    if len(colores) != 54:
        raise ValueError("Hacen falta 54 colores.")
    if set(colores) - set(COLORES):
        raise ValueError(f"Los colores solo pueden ser {' '.join(COLORES)}.")
    cara_de = {colores[i]: cara for i, cara in zip(CENTROS, CARAS)}
    if len(cara_de) != 6:
        raise ValueError("Hay dos centros con el mismo color.")
    estado = "".join(cara_de[color] for color in colores)
    validar_estado(estado)
    return estado
