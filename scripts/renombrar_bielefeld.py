"""
Renombra las imágenes y etiquetas de bielefeld_pose con nombres cortos
y actualiza colores.csv (guarda el nombre original en una columna nueva).

Modos:
  legible (por defecto): d1_c03_neon_black_bright_0200
      d1   = dataset de origen
      c03  = número de configuración de colores del cubo (ver colores.csv)
      neon_black_bright = cubo, fondo y luz (si la carpeta los tenía)
      0200 = número de la foto original
  simple: cubo_00001

Uso:
  python renombrar_bielefeld.py --carpeta bielefeld_pose              (prueba: solo muestra)
  python renombrar_bielefeld.py --carpeta bielefeld_pose --aplicar    (renombra de verdad)
  python renombrar_bielefeld.py --carpeta bielefeld_pose --modo simple --aplicar
"""
import argparse
import csv
from pathlib import Path


def nombre_legible(fila, ids_config):
    original = fila["imagen"]                      # dataset1_Tbbb_Rooo_Lyyy_2_neon_black_bright_200
    partes = original.split("_")
    dataset = partes[0].replace("dataset", "d")    # d1
    config = "_".join(partes[1:4])                 # Tbbb_Rooo_Lyyy
    num = int(partes[-1])                          # 200
    resto = partes[4:-1]                           # ['2','neon','black','bright'] o []
    condiciones = resto[1:] if len(resto) == 4 else []
    return "_".join([dataset, f"c{ids_config[config]:02d}", *condiciones, f"{num:04d}"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--carpeta", required=True)
    ap.add_argument("--modo", choices=["legible", "simple"], default="legible")
    ap.add_argument("--aplicar", action="store_true", help="Sin esto solo muestra lo que haría")
    args = ap.parse_args()

    base = Path(args.carpeta)
    ruta_csv = base / "colores.csv"
    with open(ruta_csv, newline="", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))

    if "nombre_original" in filas[0]:
        print("Esta carpeta ya está renombrada (colores.csv tiene 'nombre_original'). No hago nada.")
        return

    configs = sorted({"_".join(r["imagen"].split("_")[1:4]) for r in filas})
    ids_config = {c: i + 1 for i, c in enumerate(configs)}

    nuevos, usados = [], set()
    for i, fila in enumerate(sorted(filas, key=lambda r: r["imagen"]), start=1):
        nuevo = f"cubo_{i:05d}" if args.modo == "simple" else nombre_legible(fila, ids_config)
        if nuevo in usados:
            raise SystemExit(f"Nombre repetido: {nuevo} (de {fila['imagen']})")
        usados.add(nuevo)
        nuevos.append((fila, nuevo))

    for fila, nuevo in nuevos[:5]:
        print(f"{fila['imagen']}  ->  {nuevo}")
    print(f"... {len(nuevos)} imágenes en total, {len(configs)} configuraciones de colores")

    if not args.aplicar:
        print("\nPrueba terminada. Añade --aplicar para renombrar.")
        return

    for fila, nuevo in nuevos:
        p = fila["particion"]
        viejo = fila["imagen"]
        img = base / "images" / p / f"{viejo}.png"
        lbl = base / "labels" / p / f"{viejo}.txt"
        if not img.exists() or not lbl.exists():
            raise SystemExit(f"Falta la imagen o la etiqueta de {viejo}; no sigo.")
        img.rename(img.with_name(f"{nuevo}.png"))
        lbl.rename(lbl.with_name(f"{nuevo}.txt"))

    with open(ruta_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["particion", "imagen", "configuracion", "cara_top", "cara_right", "cara_left",
                    "nombre_original", "carpeta_original"])
        for fila, nuevo in nuevos:
            cfg = "_".join(fila["imagen"].split("_")[1:4])
            w.writerow([fila["particion"], nuevo, f"c{ids_config[cfg]:02d}", fila["cara_top"],
                        fila["cara_right"], fila["cara_left"], fila["imagen"], fila["carpeta_original"]])

    print("Hecho. Imágenes, etiquetas y colores.csv actualizados.")


if __name__ == "__main__":
    main()
