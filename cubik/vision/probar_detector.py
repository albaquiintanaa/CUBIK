"""
Prueba el detector del cubo con la cámara o con una carpeta de imágenes.

Uso, desde la carpeta del repositorio:
    python -m cubik.vision.probar_detector                          (cámara)
    python -m cubik.vision.probar_detector --camara 1               (otra cámara)
    python -m cubik.vision.probar_detector --imagenes carpeta       (guarda las imágenes dibujadas)

Con la ventana de la cámara activa: S guarda el fotograma y Esc sale. Al salir se muestra en qué
porcentaje de fotogramas se ha detectado el cubo. Todo se guarda en runs/, que no se sube a GitHub.
"""
import argparse
import time
from datetime import datetime
from pathlib import Path

import cv2

from cubik.vision.detector import DetectorCubo, dibujar_deteccion

RAIZ = Path(__file__).resolve().parents[2]
SALIDA = RAIZ / "runs" / "probar_detector"
VENTANA = "CUBIK - detector (S guarda, Esc sale)"


def probar_camara(detector, indice):
    cap = cv2.VideoCapture(indice)
    if not cap.isOpened():
        raise SystemExit(f"No se puede abrir la cámara {indice}. Prueba con --camara 1 o cierra "
                         "otros programas que la estén usando.")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    fotogramas, detectados, guardados = 0, 0, 0
    fps, anterior = 0.0, time.perf_counter()
    try:
        while True:
            ok, imagen = cap.read()
            if not ok:
                print("La cámara ha dejado de enviar imágenes.")
                break
            # No se voltea como un espejo: cambiaría la izquierda por la derecha del cubo.
            deteccion = detector.detectar(imagen)
            fotogramas += 1
            detectados += deteccion is not None

            ahora = time.perf_counter()
            instantaneo = 1 / (ahora - anterior)
            fps = instantaneo if fps == 0 else 0.9 * fps + 0.1 * instantaneo
            anterior = ahora

            vista = dibujar_deteccion(imagen.copy(), deteccion)
            estado = "cubo detectado" if deteccion is not None else "no se ve el cubo"
            cv2.putText(vista, f"{fps:.0f} FPS - {estado}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                        0.8, (0, 255, 255), 2, cv2.LINE_AA)
            cv2.imshow(VENTANA, vista)

            tecla = cv2.waitKey(1) & 0xFF
            if tecla == 27 or cv2.getWindowProperty(VENTANA, cv2.WND_PROP_VISIBLE) < 1:
                break
            if tecla in (ord("s"), ord("S")):
                # La original, sin dibujos, puede servir después para entrenar con fotos propias.
                nombre = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                guardar(SALIDA / "camara" / f"{nombre}.png", imagen)
                guardar(SALIDA / "camara" / f"{nombre}_deteccion.jpg", vista)
                guardados += 1
    finally:
        cap.release()
        cv2.destroyAllWindows()

    if fotogramas:
        print(f"Cubo detectado en {detectados} de {fotogramas} fotogramas "
              f"({100 * detectados / fotogramas:.0f} %). Media final: {fps:.0f} FPS.")
    if guardados:
        print(f"{guardados} fotogramas guardados en {SALIDA / 'camara'}")


def probar_imagenes(detector, carpeta, maximo):
    rutas = sorted(p for p in carpeta.glob("*") if p.suffix.lower() in {".png", ".jpg", ".jpeg"})
    if not rutas:
        raise SystemExit(f"No hay imágenes en {carpeta}")
    # Repartidas por toda la carpeta, porque las seguidas suelen ser casi iguales.
    rutas = rutas[::max(1, len(rutas) // maximo)][:maximo]
    for ruta in rutas:
        imagen = cv2.imread(str(ruta))
        if imagen is None:
            print(f"{ruta.name}: no se puede leer")
            continue
        deteccion = detector.detectar(imagen)
        guardar(SALIDA / "imagenes" / f"{ruta.stem}.jpg", dibujar_deteccion(imagen, deteccion))
        print(f"{ruta.name}: " + ("sin cubo" if deteccion is None else f"{deteccion.confianza:.2f}"))
    print(f"Resultados en {SALIDA / 'imagenes'}")


def guardar(ruta, imagen):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(ruta), imagen):
        print(f"No se ha podido guardar {ruta}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pesos", type=Path, default=RAIZ / "runs/pose/yolo11n_100/weights/best.pt")
    ap.add_argument("--confianza", type=float, default=0.5, help="Confianza mínima, de 0 a 1")
    ap.add_argument("--camara", type=int, default=0, help="Índice de la cámara")
    ap.add_argument("--imagenes", type=Path, help="Carpeta de imágenes, en vez de la cámara")
    ap.add_argument("--maximo", type=int, default=12, help="Número de imágenes de la carpeta")
    args = ap.parse_args()

    if not args.pesos.exists():
        raise SystemExit(f"No están los pesos en {args.pesos}. Descárgalos de Drive o usa --pesos.")
    detector = DetectorCubo(args.pesos, args.confianza)
    if args.imagenes:
        probar_imagenes(detector, args.imagenes, args.maximo)
    else:
        probar_camara(detector, args.camara)


if __name__ == "__main__":
    main()
