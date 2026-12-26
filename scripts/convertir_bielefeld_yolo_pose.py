"""
Convierte el dataset de Bielefeld ("Annotated images of Rubik's cubes with three
visible sides") a formato YOLO-pose (Ultralytics, válido para YOLOv8 y YOLO11).

Cada foto X.png tiene un X.png.pos (pickle de Python 2) con 7 puntos:
    top, tr, br, bot, bl, tl, center
y el nombre de la carpeta guarda los colores de las 3 caras visibles:
    T<9 colores>_R<9 colores>_L<9 colores>[_cubo_fondo_luz]

Uso:
    python convertir_bielefeld_yolo_pose.py --origen RUBIK --destino bielefeld_pose

donde RUBIK es la carpeta que contiene dataset1, dataset2, dataset3 y dataset4.

El reparto train/val/test se hace POR CONFIGURACIÓN del cubo (no por foto),
para que las fotos casi iguales de una misma escena no caigan en train y test a la vez.
"""
import argparse
import csv
import hashlib
import pickle
import shutil
from pathlib import Path

import cv2

PUNTOS = ["top", "tr", "br", "bot", "bl", "tl", "center"]
# Al voltear la imagen en horizontal, tl<->tr y bl<->br se intercambian.
FLIP_IDX = [0, 5, 4, 3, 2, 1, 6]
MARGEN = 0.05  # margen de la caja alrededor de las esquinas (5 %)


def leer_pos(ruta):
    with open(ruta, "rb") as f:
        datos = pickle.load(f, encoding="latin1")
    # Normalmente es un diccionario (un cubo); por si acaso aceptamos una lista.
    return datos if isinstance(datos, list) else [datos]


def configuracion(carpeta):
    """'Tggg..._Rwww..._Lrrr..._1_normal_white_normal' -> 'Tggg..._Rwww..._Lrrr...'"""
    return "_".join(carpeta.split("_")[:3])


def particion(config, val=0.15, test=0.15):
    h = int(hashlib.md5(config.encode()).hexdigest(), 16) % 1000 / 1000
    if h < test:
        return "test"
    if h < test + val:
        return "val"
    return "train"


def linea_yolo(cubo, ancho, alto):
    pts = []
    for nombre in PUNTOS:
        if nombre in cubo:
            x, y = float(cubo[nombre][0]), float(cubo[nombre][1])
            pts.append((x, y, 2))  # 2 = visible
        else:
            pts.append((0.0, 0.0, 0))  # 0 = no anotado
    vis = [(x, y) for x, y, v in pts if v > 0]
    if len(vis) < 3:
        return None
    xs, ys = [p[0] for p in vis], [p[1] for p in vis]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    mx, my = (x1 - x0) * MARGEN, (y1 - y0) * MARGEN
    x0, x1 = max(0, x0 - mx), min(ancho, x1 + mx)
    y0, y1 = max(0, y0 - my), min(alto, y1 + my)
    caja = [(x0 + x1) / 2 / ancho, (y0 + y1) / 2 / alto, (x1 - x0) / ancho, (y1 - y0) / alto]
    kps = []
    for x, y, v in pts:
        kps += [x / ancho, y / alto, v]
    return "0 " + " ".join(f"{v:.6f}" if isinstance(v, float) else str(v) for v in caja + kps)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--origen", required=True, help="Carpeta con dataset1..dataset4")
    ap.add_argument("--destino", required=True, help="Carpeta de salida")
    args = ap.parse_args()

    origen, destino = Path(args.origen), Path(args.destino)
    for p in ["train", "val", "test"]:
        (destino / "images" / p).mkdir(parents=True, exist_ok=True)
        (destino / "labels" / p).mkdir(parents=True, exist_ok=True)

    filas, cuenta = [], {"train": 0, "val": 0, "test": 0}
    for img in sorted(origen.glob("dataset*/*/*.png")):
        pos = img.with_name(img.name + ".pos")
        if not pos.exists():
            continue
        im = cv2.imread(str(img))
        if im is None:
            continue
        alto, ancho = im.shape[:2]
        lineas = [l for l in (linea_yolo(c, ancho, alto) for c in leer_pos(pos)) if l]
        if not lineas:
            continue

        carpeta = img.parent.name
        config = configuracion(carpeta)
        parte = particion(config)
        nombre = f"{img.parent.parent.name}_{carpeta}_{img.stem}"
        shutil.copy2(img, destino / "images" / parte / f"{nombre}.png")
        (destino / "labels" / parte / f"{nombre}.txt").write_text("\n".join(lineas) + "\n")
        cuenta[parte] += 1

        # Colores de las caras visibles (para evaluar la lectura de colores)
        t, r, l = (config.split("_") + ["", "", ""])[:3]
        filas.append([parte, nombre, t[1:], r[1:], l[1:], carpeta])

    with open(destino / "colores.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["particion", "imagen", "cara_top", "cara_right", "cara_left", "carpeta_original"])
        w.writerows(filas)

    (destino / "data.yaml").write_text(
        f"path: {destino.resolve().as_posix()}\n"
        "train: images/train\nval: images/val\ntest: images/test\n\n"
        f"kpt_shape: [{len(PUNTOS)}, 3]\n"
        f"flip_idx: {FLIP_IDX}\n\n"
        "names:\n  0: rubik_cube\n"
        f"# puntos: {', '.join(PUNTOS)}\n"
    )
    print("Imágenes por partición:", cuenta)


if __name__ == "__main__":
    main()
