import cv2
import numpy as np
import pytest
from panda3d.core import NodePath, Quat
from scipy.spatial.transform import Rotation

from cubik.comun.estado import RESUELTO
from cubik.comun.paquete import PaqueteVision
from cubik.comun.pose import Pose, pose_a_panda3d

LADO = 57  # milímetros


def nodo_panda(pose):
    posicion, cuaternion = pose_a_panda3d(pose)
    camara = NodePath("camara")
    cubo = camara.attachNewNode("cubo")
    cubo.setPos(*posicion)
    cubo.setQuat(Quat(*cuaternion))
    return camara, cubo


def test_cubo_de_frente():
    # Cara F hacia la cámara y U hacia arriba, a 300 mm, 20 a la derecha y 10 por debajo.
    pose = Pose([np.pi, 0, 0], [20, 10, 300])
    posicion, cuaternion = pose_a_panda3d(pose)
    assert np.allclose(posicion, [20, 300, -10])
    assert np.allclose(np.abs(cuaternion), [1, 0, 0, 0])  # sin girar respecto a Panda3D


@pytest.mark.parametrize("semilla", range(10))
def test_panda3d_coloca_los_puntos_igual_que_opencv(semilla):
    azar = np.random.default_rng(semilla)
    pose = Pose(Rotation.random(random_state=semilla).as_rotvec(), azar.uniform(-200, 500, 3))
    camara, cubo = nodo_panda(pose)
    for x, y, z in azar.uniform(-LADO / 2, LADO / 2, (8, 3)):
        # El mismo punto, en la cámara de OpenCV y en la de Panda3D
        cx, cy, cz = cv2.Rodrigues(pose.rvec)[0] @ [x, y, z] + pose.tvec
        assert np.allclose(camara.getRelativePoint(cubo, (x, -z, y)), [cx, cz, -cy], atol=1e-2)


def test_admite_la_salida_de_solvepnp():
    m = LADO / 2
    puntos = np.array([[x, y, z] for x in (-m, m) for y in (-m, m) for z in (-m, m)])
    camara = np.array([[900, 0, 640], [0, 900, 360], [0, 0, 1]], dtype=float)
    rvec, tvec = np.array([2.6, 0.4, 0.3]), np.array([15.0, -20.0, 350.0])
    imagen, _ = cv2.projectPoints(puntos, rvec, tvec, camara, None)
    ok, rvec_pnp, tvec_pnp = cv2.solvePnP(puntos, imagen, camara, None)
    pose = Pose(rvec_pnp, tvec_pnp)
    assert ok and pose.rvec.shape == pose.tvec.shape == (3,)
    assert np.allclose(pose.rvec, rvec, atol=1e-3)
    assert np.allclose(pose.tvec, tvec, atol=1e-1)


@pytest.mark.parametrize("rvec, tvec", [([0, 0], [0, 0, 0]), ([0, 0, 0], [0, np.nan, 0])])
def test_poses_no_validas(rvec, tvec):
    with pytest.raises(ValueError):
        Pose(rvec, tvec)


def test_paquete():
    vacio = PaqueteVision()
    assert vacio.estado is vacio.pose is vacio.ultimo_giro is None
    pose = Pose([0, 0, 0], [0, 0, 300])
    paquete = PaqueteVision(RESUELTO, pose, "R'", 1)
    assert (paquete.estado, paquete.pose, paquete.ultimo_giro) == (RESUELTO, pose, "R'")


@pytest.mark.parametrize("datos", [
    {"estado": "UUU"},
    {"ultimo_giro": "R3", "num_giros": 1},
    {"ultimo_giro": "R"},        # falta contar el giro
    {"num_giros": 2},            # falta decir cuál ha sido
])
def test_paquetes_no_validos(datos):
    with pytest.raises(ValueError):
        PaqueteVision(**datos)
