"""
Pose del cubo respecto a la cámara, tal como sale de solvePnP, y su conversión a Panda3D.

Ejes (todos forman sistemas a derechas):
    cubo en OpenCV    origen en el centro del cubo, X hacia R, Y hacia U, Z hacia F
    cámara en OpenCV  X a la derecha, Y hacia abajo, Z hacia delante
    cubo en Panda3D   origen en el centro del cubo, X hacia R, Y hacia B, Z hacia U
    cámara en Panda3D X a la derecha, Y hacia delante, Z hacia arriba

Los puntos 3D que se pasen a solvePnP tienen que estar en milímetros y en los ejes del cubo.
"""
from dataclasses import dataclass

import numpy as np
from scipy.spatial.transform import Rotation

# Cambios de ejes de OpenCV a Panda3D
CAMARA_A_PANDA = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
CUBO_A_PANDA = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])


@dataclass(frozen=True, eq=False)
class Pose:
    """rvec (vector de rotación, en radianes) y tvec (en milímetros) de solvePnP."""
    rvec: np.ndarray
    tvec: np.ndarray

    def __post_init__(self):
        for nombre in ("rvec", "tvec"):
            vector = np.array(getattr(self, nombre), dtype=float).ravel()  # solvePnP da (3, 1)
            if vector.shape != (3,) or not np.isfinite(vector).all():
                raise ValueError(f"{nombre} debe tener 3 números.")
            object.__setattr__(self, nombre, vector)


def pose_a_panda3d(pose):
    """Devuelve la posición (x, y, z), en milímetros, y el cuaternión (w, x, y, z) para Panda3D.

    Son relativos a la cámara, así que el cubo debe colgar de ella:
        posicion, cuaternion = pose_a_panda3d(pose)
        cubo.reparentTo(base.camera)
        cubo.setPos(*posicion)
        cubo.setQuat(Quat(*cuaternion))
    """
    posicion = CAMARA_A_PANDA @ pose.tvec
    rotacion = CAMARA_A_PANDA @ Rotation.from_rotvec(pose.rvec).as_matrix() @ CUBO_A_PANDA.T
    x, y, z, w = Rotation.from_matrix(rotacion).as_quat()
    return tuple(posicion.tolist()), (float(w), float(x), float(y), float(z))
