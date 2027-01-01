"""
Entrena un modelo YOLO-pose que localiza el cubo y sus 7 puntos.

Uso:
    python scripts/entrenar_yolo_pose.py --datos ../bielefeld_pose/data.yaml --nombre prueba --epocas 3
    python scripts/entrenar_yolo_pose.py --datos ../bielefeld_pose/data.yaml --nombre yolo11n_100

Los resultados y los pesos se guardan en runs/pose/<nombre>, que no se sube a GitHub. El mejor
modelo según validación es weights/best.pt. El conjunto de test no se usa aquí: se evalúa al final
con evaluar_yolo_pose.py.
"""
import argparse
from pathlib import Path

from ultralytics import YOLO

RAIZ = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos", required=True, help="Ruta del data.yaml")
    ap.add_argument("--nombre", required=True, help="Nombre del experimento")
    ap.add_argument("--modelo", default="yolo11n-pose.pt", help="Modelo preentrenado de partida")
    ap.add_argument("--epocas", type=int, default=100)
    ap.add_argument("--imgsz", type=int, default=640, help="Tamaño de imagen")
    ap.add_argument("--batch", type=int, default=16, help="Bajarlo si la GPU se queda sin memoria")
    ap.add_argument("--workers", type=int, default=1,
                    help="Procesos que cargan imágenes (al validar se usa el doble; cada uno ocupa 1,5 GB)")
    ap.add_argument("--device", default="0", help="0 = primera GPU; cpu = sin GPU")
    args = ap.parse_args()

    modelo = YOLO(args.modelo)
    modelo.train(data=args.datos, epochs=args.epocas, imgsz=args.imgsz, batch=args.batch,
                 workers=args.workers, device=args.device, project=str(RAIZ / "runs" / "pose"),
                 name=args.nombre, seed=0)

    print("Dispositivo:", modelo.trainer.device)
    print("Mejor modelo:", modelo.trainer.best)


if __name__ == "__main__":
    main()
