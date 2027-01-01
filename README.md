# CUBIK

Sistema que reconoce un **cubo de Rubik real** con la cámara, lo reproduce en un
**gemelo digital 3D** y guía a cualquier persona **giro a giro** hasta resolverlo,
corrigiéndola si se equivoca.

Trabajo de curso de Visión por Computador (ULPGC, curso 2026/27).

> **Estado:** en desarrollo. De momento están los scripts de preparación de datos;
> los módulos de `cubik/` aún no están implementados.

## Cómo funcionará

Cámara → detección del cubo (YOLO-pose) → pose 3D (solvePnP) → lectura de colores →
estado del cubo → solución (Kociemba / método por capas) → gemelo 3D + flechas AR

En paralelo: reconocimiento de giros (flujo óptico) y de manos (MediaPipe).

## Estructura

| Carpeta | Contenido |
|---|---|
| `cubik/comun/` | Estado del cubo, notación de giros y solución |
| `cubik/vision/` | Detección, calibración, pose 3D, colores y giros |
| `cubik/gemelo3d/` | Gemelo digital 3D, animación y flechas AR |
| `cubik/manos/` | Detección de manos e interacción |
| `cubik/app/` | Aplicación final |
| `scripts/` | Preparación de datos, entrenamiento y evaluación |
| `modelos3d/` | Modelo de Blender (`.blend`) y modelos exportados |
| `tests/` | Pruebas |
| `docs/` | Documentación |
| `memoria/` | Memoria en LaTeX |

## Entorno y puesta en marcha

El entorno se llama **`cubik`** y usa Python **3.11** en Windows de 64 bits. Las librerías y sus
versiones están en [environment.yml](environment.yml). Hace falta tener instalado Conda.

### 1. Instalar el SDK de Windows 11 (solo la primera vez)

`kociemba` se compila al instalarse y necesita Visual Studio con el SDK de Windows:

1. Abrir **Visual Studio Installer** y pulsar **Modificar**.
2. En **Componentes individuales**, marcar **SDK de Windows 11 (10.0.28000.2957)** e instalarlo.
3. Cerrar y volver a abrir VS Code.

### 2. Crear el entorno

Desde la carpeta del repositorio, en Anaconda Prompt o en una terminal con Conda:

```powershell
conda env create -f environment.yml
conda activate cubik
```

Si `kociemba` falla con `Unable to find a compatible Visual Studio installation`, hay que añadir
la carpeta del instalador de Visual Studio al `PATH` de esa terminal (en PowerShell):

```powershell
$env:Path += ";${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer"
```

Después se repite la instalación. Si el entorno `cubik` ya se había creado a medias, en lugar de
`create` se usa `conda env update -n cubik -f environment.yml`.

### 3. Dejar un solo OpenCV

`ultralytics` instala `opencv-python`, que choca con el `opencv-contrib-python` que usa `mediapipe`.
Con el entorno activado, se quita el primero y se reinstala el segundo:

```powershell
python -m pip uninstall -y opencv-python
python -m pip install --force-reinstall --no-deps opencv-contrib-python==5.1.0.95
```

Después, `pip check` avisará de que a `ultralytics` le falta `opencv-python`. Es lo esperado:
usa el OpenCV del paquete contrib.

### 4. Comprobar la instalación

```powershell
python -c "import cv2, ultralytics, mediapipe, panda3d, kociemba; print(kociemba.solve('DRLUUBFBRBLURRLRUBLRDDFDLFUFUFFDBRDUBRUFLLFDDBFLUBLRBD'))"
```

Debe terminar mostrando una lista de giros, sin errores.

### 5. Usar la GPU (opcional)

`environment.yml` instala PyTorch para CPU. Sin GPU todo funciona igual, pero más lento, sobre todo
al entrenar. Con una GPU NVIDIA y un controlador compatible con CUDA 12.6 o superior
(se ve al ejecutar `nvidia-smi`), se puede instalar la versión con CUDA:

```powershell
python -m pip install "torch==2.14.1+cu126" "torchvision==0.29.1+cu126" --index-url https://download.pytorch.org/whl/cu126
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

El segundo comando debe mostrar `True`.

## Datos y pesos

Los datasets y los pesos entrenados (`.pt`) **no se suben al repositorio**: se guardan en Drive.

Para preparar el dataset de Bielefeld en formato YOLO-pose, con el entorno `cubik` activado:

```bash
python scripts/convertir_bielefeld_yolo_pose.py --origen RUBIK --destino bielefeld_pose
python scripts/renombrar_bielefeld.py --carpeta bielefeld_pose            # solo muestra los cambios
python scripts/renombrar_bielefeld.py --carpeta bielefeld_pose --aplicar  # renombra
```

`RUBIK` es la carpeta que contiene `dataset1` a `dataset4`.

## Detector del cubo

Un modelo YOLO-pose localiza el cubo y 7 de sus esquinas. Los pesos entrenados están en Drive y se
guardan en `runs/pose/yolo11n_100/weights/best.pt`. Con el entorno `cubik` activado:

```powershell
# Probar con la cámara (S guarda el fotograma, Esc sale)
python -m cubik.vision.probar_detector

# Probar con una carpeta de imágenes
python -m cubik.vision.probar_detector --imagenes ../bielefeld_pose/images/val

# Entrenar
python scripts/entrenar_yolo_pose.py --datos ../bielefeld_pose/data.yaml --nombre yolo11n_100
```

Las métricas de validación y test están en [memoria/resultados](memoria/resultados), y se calculan con
`scripts/evaluar_yolo_pose.py`.

## Forma de trabajar

### Ramas

| Rama | Para qué | Cómo se actualiza |
|---|---|---|
| `main` | Versiones estables | Solo desde `develop`, al cerrar un hito o para una entrega |
| `develop` | Trabajo integrado (rama por defecto) | Pull request desde una rama `feature/` |
| `feature/<número>-<nombre>` | Una tarea, con el número de su issue: `feature/6-calibracion` | Commits directos |

`main` y `develop` están protegidas: solo se cambian mediante pull request.

### Pasos de una tarea

1. Elegir un issue del tablero CUBIK (Pendiente · Por hacer · En curso · En revisión · Hecho)
   y moverlo a «En curso». Como máximo, dos tareas en curso por persona.
2. Crear la rama desde `develop` actualizada:

   ```bash
   git switch develop
   git pull
   git switch -c feature/6-calibracion
   ```

3. Hacer commits en español con prefijo: `feat:`, `fix:`, `docs:`, `datos:`, `exp:`.
4. Abrir un pull request pequeño hacia `develop` con `Closes #6` en la descripción
   y mover la tarea a «En revisión».
5. Lo revisa la otra persona. GitHub no exige su aprobación: si no contesta en 24 h se puede
   fusionar, salvo cambios en `cubik/comun/`, que siempre necesitan acuerdo.
6. Fusionar con *squash merge* y borrar la rama.

### Cerrar un hito o preparar una entrega

Abrir un pull request de `develop` a `main` y fusionarlo con *merge commit*, no con *squash*,
para que las dos ramas conserven el mismo historial.

## Equipo

- Alba Ramos Quintana ([@albaquiintanaa](https://github.com/albaquiintanaa))
- Néstor Jesús Henríquez Medina ([@NestorJHM](https://github.com/NestorJHM))
