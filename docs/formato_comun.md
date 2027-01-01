# Formato común

Cómo se representan el cubo, los giros y la pose, y qué pasa la visión al gemelo 3D. El código está
en `cubik/comun/`.

## Estado

Un texto de **54 letras** con las caras en el orden **U R F D L B**, el formato de `kociemba`.
Cada letra dice a qué cara pertenece el color de la pegatina (`U`, `R`, `F`, `D`, `L` o `B`).

| Cara | U (arriba) | R (derecha) | F (frente) | D (abajo) | L (izquierda) | B (detrás) |
|---|---|---|---|---|---|---|
| Posiciones | 0-8 | 9-17 | 18-26 | 27-35 | 36-44 | 45-53 |
| Centro | 4 | 13 | 22 | 31 | 40 | 49 |

Las 9 pegatinas de cada cara van por filas, de izquierda a derecha y de arriba abajo, tal como se ven
en este desplegable:

```
             U1 U2 U3
             U4 U5 U6
             U7 U8 U9

 L1 L2 L3    F1 F2 F3    R1 R2 R3    B1 B2 B3
 L4 L5 L6    F4 F5 F6    R4 R5 R6    B4 B5 B6
 L7 L8 L9    F7 F8 F9    R7 R8 R9    B7 B8 B9

             D1 D2 D3
             D4 D5 D6
             D7 D8 D9
```

- **F, R, B y L** se miran de frente, con U hacia arriba.
- **U** se mira desde arriba, con F en la parte de abajo.
- **D** se mira desde abajo, con F en la parte de arriba.

`desde_colores` convierte 54 colores (`w` `y` `r` `o` `g` `b`), en este mismo orden, a letras de
cara. El color de cada centro decide la cara, así que no importa qué color esté arriba.

`validar_estado` comprueba la longitud, las letras, los centros y que haya 9 pegatinas por cara. Un cubo
imposible puede pasar esa validación; lo detecta `resolver`.

## Giros

Notación estándar, mirando de frente la cara que se gira:

| Giro | Significado |
|---|---|
| `R` | Un cuarto de vuelta en el sentido de las agujas del reloj |
| `R'` | Un cuarto de vuelta en sentido contrario |
| `R2` | Media vuelta |

Igual para U, F, D, L y B. Una secuencia es un texto (`"R U R'"`) o una lista (`["R", "U", "R'"]`).

## Pose

`Pose` guarda `rvec` y `tvec` tal como salen de `solvePnP`: posición y rotación del cubo respecto a la
cámara, con `tvec` en **milímetros**. `pose_a_panda3d` los convierte a los ejes de Panda3D.

| Ejes | Origen | X | Y | Z |
|---|---|---|---|---|
| Cubo en `solvePnP` | Centro del cubo | hacia R | hacia U | hacia F |
| Cámara en OpenCV | Cámara | derecha | abajo | delante |
| Cubo en Panda3D | Centro del cubo | hacia R | hacia B | hacia U |
| Cámara en Panda3D | Cámara | derecha | delante | arriba |

Para que la conversión sea correcta:

- Los puntos 3D que se pasan a `solvePnP` tienen que estar en los ejes del cubo de la tabla y en
  milímetros.
- El modelo 3D tiene que tener el origen en su centro, U hacia +Z y F hacia -Y. En Blender es la
  orientación en la que la vista frontal muestra la cara F.

## Paquete de cada fotograma

`PaqueteVision` es lo que la visión pasa al gemelo 3D:

| Campo | Contenido | Si no se conoce |
|---|---|---|
| `estado` | Estado del cubo | `None` |
| `pose` | `Pose` del cubo | `None` (no se ve el cubo) |
| `ultimo_giro` | Último giro detectado | `None` |
| `num_giros` | Giros detectados desde el principio | `0` |

`ultimo_giro` se repite hasta que se detecta otro. Hay un giro nuevo cuando `num_giros` aumenta; así se
distinguen dos `R` seguidos de uno solo.

## Ejemplo

```python
from cubik.comun.estado import RESUELTO, esta_resuelto
from cubik.comun.giros import aplicar_secuencia
from cubik.comun.paquete import PaqueteVision
from cubik.comun.pose import Pose, pose_a_panda3d
from cubik.comun.solucion import resolver

estado = aplicar_secuencia(RESUELTO, "R U F' L2")
solucion = resolver(estado)
print(solucion, esta_resuelto(aplicar_secuencia(estado, solucion)))

paquete = PaqueteVision(estado, Pose([3.14, 0, 0], [0, 0, 300]), "L2", 4)
posicion, cuaternion = pose_a_panda3d(paquete.pose)
print(posicion, cuaternion)
```
