"""
Evalúa un modelo YOLO-pose y guarda sus métricas en un JSON para la memoria.

Uso:
    python scripts/evaluar_yolo_pose.py --datos ../bielefeld_pose/data.yaml --particion val \
        --pesos runs/pose/yolo11n_100/weights/best.pt --salida memoria/resultados/yolo_pose_val.json

El conjunto de test solo se evalúa una vez, con el modelo definitivo. Por eso el programa no
sobrescribe un archivo de métricas que ya existe.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image
from ultralytics import YOLO

RAIZ = Path(__file__).resolve().parent.parent
PUNTOS = ["top", "tr", "br", "bot", "bl", "tl", "center"]


def resumen(metrica):
    return {"precision": round(float(metrica.mp), 4), "recall": round(float(metrica.mr), 4),
            "mAP50": round(float(metrica.map50), 4), "mAP50-95": round(float(metrica.map), 4)}


def error_en_pixeles(carpeta_datos, particion, carpeta_predicciones):
    """Distancia entre cada punto predicho y el anotado, en píxeles de la imagen original."""
    errores, sin_prediccion = [], 0  # sin detectar o descartadas por Ultralytics
    for etiqueta in sorted((carpeta_datos / "labels" / particion).glob("*.txt")):
        prediccion = carpeta_predicciones / etiqueta.name
        if not prediccion.exists():
            sin_prediccion += 1
            continue
        with Image.open(carpeta_datos / "images" / particion / f"{etiqueta.stem}.png") as im:
            tamano = im.size
        # Un cubo por imagen: la primera línea es la detección con más confianza.
        real, predicho = [np.array(ruta.read_text().splitlines()[0].split(), float)[5:26]
                          .reshape(7, 3)[:, :2] * tamano for ruta in (etiqueta, prediccion)]
        errores.append(np.linalg.norm(real - predicho, axis=1))
    errores = np.array(errores)
    return {"media": round(float(errores.mean()), 2), "mediana": round(float(np.median(errores)), 2),
            "percentil_95": round(float(np.percentile(errores, 95)), 2),
            "maximo": round(float(errores.max()), 2),
            "media_por_punto": dict(zip(PUNTOS, errores.mean(axis=0).round(2).tolist())),
            "imagenes_medidas": len(errores), "imagenes_sin_prediccion": sin_prediccion}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos", required=True, help="Ruta del data.yaml")
    ap.add_argument("--pesos", required=True, help="Modelo entrenado (.pt)")
    ap.add_argument("--particion", choices=["val", "test"], required=True)
    ap.add_argument("--salida", required=True, help="JSON de métricas")
    ap.add_argument("--imgsz", type=int, default=640, help="Tamaño de imagen")
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--device", default="0", help="0 = primera GPU; cpu = sin GPU")
    args = ap.parse_args()

    salida = Path(args.salida)
    if salida.exists():
        raise SystemExit(f"Ya existe {salida}: esta evaluación está hecha.")

    pesos = Path(args.pesos)
    experimento = pesos.resolve().parent.parent.name
    r = YOLO(pesos).val(data=args.datos, split=args.particion, imgsz=args.imgsz, batch=args.batch,
                        device=args.device, workers=1, save_txt=True, project=str(RAIZ / "runs" / "pose"),
                        name=f"{experimento}_{args.particion}")

    metricas = {"experimento": experimento, "particion": args.particion, "imagenes": int(r.nt_per_image.sum()),
                "imgsz": args.imgsz, "caja": resumen(r.box), "puntos": resumen(r.pose),
                "error_puntos_px": error_en_pixeles(Path(args.datos).resolve().parent,
                                                    args.particion, r.save_dir / "labels"),
                "ms_por_imagen": {k: round(v, 2) for k, v in r.speed.items()}}
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(metricas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metricas, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
