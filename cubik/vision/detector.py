"""
Detector del cubo: localiza su caja y 7 puntos con el modelo YOLO-pose entrenado.

Uso:
    detector = DetectorCubo("runs/pose/yolo11n_100/weights/best.pt")
    deteccion = detector.detectar(imagen)      # None si no hay cubo
    dibujar_deteccion(imagen, deteccion)

Los 7 puntos son las esquinas visibles cuando se ven tres caras: las 6 del contorno, desde la de
arriba y en el sentido de las agujas del reloj, y "center", la esquina más cercana a la cámara,
donde se juntan las tres caras.
"""
from dataclasses import dataclass

import cv2
import numpy as np
from ultralytics import YOLO

PUNTOS = ["top", "tr", "br", "bot", "bl", "tl", "center"]
ARISTAS = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (6, 1), (6, 3), (6, 5)]

VERDE, ROJO, BLANCO, NEGRO = (0, 255, 0), (0, 0, 255), (255, 255, 255), (0, 0, 0)


@dataclass(frozen=True, eq=False)
class Deteccion:
    """Cubo encontrado en una imagen. Las coordenadas están en píxeles."""
    caja: np.ndarray               # x1, y1, x2, y2
    confianza: float
    puntos: np.ndarray             # (7, 2), en el orden de PUNTOS
    confianza_puntos: np.ndarray   # (7,)


class DetectorCubo:
    def __init__(self, pesos, confianza=0.5):
        self.modelo = YOLO(pesos)
        self.confianza = confianza

    def detectar(self, imagen):
        """Devuelve la Deteccion con más confianza de una imagen BGR, o None si no hay cubo."""
        r = self.modelo.predict(imagen, conf=self.confianza, verbose=False)[0]
        if len(r.boxes) == 0:
            return None
        i = int(r.boxes.conf.argmax())
        return Deteccion(r.boxes.xyxy[i].cpu().numpy(), float(r.boxes.conf[i]),
                         r.keypoints.xy[i].cpu().numpy(), r.keypoints.conf[i].cpu().numpy())


def _texto(imagen, texto, posicion, color=BLANCO):
    for grosor, c in ((4, NEGRO), (1, color)):
        cv2.putText(imagen, texto, posicion, cv2.FONT_HERSHEY_SIMPLEX, 0.6, c, grosor, cv2.LINE_AA)


def dibujar_deteccion(imagen, deteccion):
    """Dibuja sobre la imagen la caja, las aristas visibles y los puntos.

    Un punto sale en rojo si el modelo no está seguro de él (confianza menor que 0,5).
    """
    if deteccion is None:
        return imagen
    x1, y1, x2, y2 = deteccion.caja.round().astype(int).tolist()
    cv2.rectangle(imagen, (x1, y1), (x2, y2), VERDE, 2)
    _texto(imagen, f"cubo {deteccion.confianza:.2f}", (x1, max(y1 - 8, 18)))

    puntos = [tuple(p) for p in deteccion.puntos.round().astype(int).tolist()]
    for a, b in ARISTAS:
        cv2.line(imagen, puntos[a], puntos[b], BLANCO, 1, cv2.LINE_AA)
    for nombre, punto, confianza in zip(PUNTOS, puntos, deteccion.confianza_puntos):
        cv2.circle(imagen, punto, 6, VERDE if confianza >= 0.5 else ROJO, -1)
        _texto(imagen, nombre, (punto[0] + 8, punto[1] - 8))
    return imagen
