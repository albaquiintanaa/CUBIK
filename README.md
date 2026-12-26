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

## Datos y pesos

Los datasets y los pesos entrenados (`.pt`) **no se suben al repositorio**: se guardan en Drive.

Para preparar el dataset de Bielefeld en formato YOLO-pose (requiere `opencv-python`):

```bash
python scripts/convertir_bielefeld_yolo_pose.py --origen RUBIK --destino bielefeld_pose
python scripts/renombrar_bielefeld.py --carpeta bielefeld_pose            # solo muestra los cambios
python scripts/renombrar_bielefeld.py --carpeta bielefeld_pose --aplicar  # renombra
```

`RUBIK` es la carpeta que contiene `dataset1` a `dataset4`.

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
