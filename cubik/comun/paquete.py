"""Datos que la visión del cubo real pasa al gemelo 3D en cada fotograma."""
from dataclasses import dataclass

from cubik.comun.estado import validar_estado
from cubik.comun.giros import validar_giro
from cubik.comun.pose import Pose


@dataclass(frozen=True, eq=False)
class PaqueteVision:
    """Lo que se sabe del cubo en un fotograma. Un campo es None si todavía no se conoce.

    El último giro se repite en los fotogramas siguientes. Para saber si hay uno nuevo se mira si
    num_giros ha aumentado: así se distinguen dos R seguidos de un solo R.
    """
    estado: str | None = None
    pose: Pose | None = None         # None si no se ve el cubo
    ultimo_giro: str | None = None
    num_giros: int = 0               # giros detectados desde el principio

    def __post_init__(self):
        if self.estado is not None:
            validar_estado(self.estado)
        if self.ultimo_giro is not None:
            validar_giro(self.ultimo_giro)
        if (self.ultimo_giro is None) != (self.num_giros == 0) or self.num_giros < 0:
            raise ValueError("num_giros debe ser 0 si no hay giros y mayor que 0 si los hay.")
