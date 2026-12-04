# Documento de Diseño: River Crossing (Turistas y Residentes)

**Curso:** SICI 4029 Fundamentos de Sistemas Operativos
**Integrantes:** Alondra Cáez Canino, Kevin G. Rivera Tirado

---

## 1. Descripción del problema

Este proyecto implementa en Python el problema clásico de sincronización **River Crossing** (*The Little Book of Semaphores*, Allen B. Downey, sección 5.2). En la versión original los pasajeros son *hackers* y *serfs*; en este proyecto son **turistas** (`Tourist`) y **residentes** (`Resident`).

Un bote transporta pasajeros desde un muelle hasta la otra orilla. Cada pasajero es un **hilo (thread)** independiente que llega al muelle en un momento aleatorio y debe esperar hasta poder abordar.

### 1.1 Reglas

| # | Regla |
|---|---|
| 1 | El bote sale con **exactamente 4 pasajeros**. |
| 2 | Combinaciones **permitidas**: 4 turistas, 4 residentes, o 2 turistas + 2 residentes. |
| 3 | Combinación **prohibida**: 3 de un grupo + 1 del otro. |
| 4 | Los 4 pasajeros de un bote abordan antes que cualquier pasajero del próximo bote. |
| 5 | Después de que los 4 abordan, **exactamente uno** de ellos (el capitán) rema el bote. |

### 1.2 ¿Por qué es un problema de concurrencia?

Los pasajeros llegan en un orden impredecible y todos intentan leer y modificar los mismos contadores del muelle. Sin sincronización:

- Dos pasajeros podrían actualizar un contador al mismo tiempo y perder un valor (**condición de carrera**).
- Se podrían formar botes inválidos (3 + 1) o con más de 4 personas.
- Pasajeros de dos botes distintos podrían mezclarse al abordar.
- Dos pasajeros podrían creer que son el capitán, o ninguno.

El reto es coordinar los hilos para que **siempre** se cumplan las reglas, sin importar el orden en que lleguen.

---

## 2. Conceptos

### 2.1 Proceso e hilo

| Concepto | Definición | En el proyecto |
|---|---|---|
| **Proceso** | Un programa en ejecución, con su propio espacio de memoria. | El programa al ejecutar `main.py`. |
| **Hilo (thread)** | Una unidad de ejecución dentro de un proceso. Los hilos de un mismo proceso **comparten la memoria**. | Cada turista y cada residente. |

Como los hilos comparten memoria, pueden usar los mismos objetos (el muelle, el bote, el registrador), pero también pueden interferir entre sí si acceden a los mismos datos al mismo tiempo.

### 2.2 Concurrencia

**Concurrencia** es tener varias tareas en progreso durante el mismo periodo de tiempo, turnándose el uso del CPU. No es lo mismo que **paralelismo**, que es ejecutar varias tareas exactamente al mismo tiempo en distintos núcleos.

En Python, el **GIL** (*Global Interpreter Lock*) hace que los hilos se turnen en vez de ejecutarse en paralelo. Esto no elimina el problema: el sistema operativo puede interrumpir un hilo en cualquier momento, incluso a mitad de una operación, así que la sincronización sigue siendo necesaria.

### 2.3 Recurso compartido y sección crítica

- **Recurso compartido:** dato u objeto que varios hilos leen o modifican. En este proyecto: los contadores `tourists_waiting` y `residents_waiting`, la lista `current_boat` del bote que se está llenando, y la salida del registrador.
- **Sección crítica:** la parte del código que accede a un recurso compartido. Solo **un hilo a la vez** debe ejecutarla. En `Dock.arrive()`, la sección crítica va desde `mutex.acquire()` hasta `mutex.release()`.

### 2.4 Condición de carrera

Ocurre cuando el resultado depende del orden en que se ejecutan los hilos. Ejemplo si los contadores no estuvieran protegidos:

| Paso | Turista A | Turista B | `tourists_waiting` |
|---|---|---|---|
| 1 | lee el valor (1) | | 1 |
| 2 | | lee el valor (1) | 1 |
| 3 | guarda 1 + 1 | | 2 |
| 4 | | guarda 1 + 1 | **2** (debería ser 3) |

Se pierde un turista. Por eso los contadores solo se modifican dentro del mutex.

### 2.5 Mutex (exclusión mutua)

Un **mutex** es un candado que garantiza que solo un hilo esté en la sección crítica.

- `acquire()`: toma el candado. Si otro hilo lo tiene, espera.
- `release()`: suelta el candado para que otro hilo pueda entrar.

En el proyecto, el mutex del muelle se implementa como `threading.Semaphore(1)`, siguiendo la solución del libro. El `Logger` y la lista `current_boat` usan `threading.Lock()`, que es el mutex de Python.

### 2.6 Semáforo

Un **semáforo** es un contador de permisos:

- `acquire()`: si el contador es mayor que 0, le resta 1 y continúa. Si es 0, el hilo se **bloquea** hasta que haya un permiso.
- `release(n)`: le suma `n` al contador y despierta hasta `n` hilos que estaban esperando.

| Semáforo | Valor inicial | Uso |
|---|---|---|
| `mutex` | 1 | Exclusión mutua: un solo hilo a la vez revisa los contadores |
| `tourist_sem` | 0 | "Portón" de los turistas: esperan hasta que se forme un bote |
| `resident_sem` | 0 | "Portón" de los residentes |

Un mutex es un caso especial de semáforo con valor inicial 1.

### 2.7 Barrera

Una **barrera** es un punto de encuentro: ningún hilo continúa hasta que lleguen N hilos. Se usa `threading.Barrier(4)` para que el capitán no reme hasta que los 4 pasajeros hayan abordado. La barrera de Python se reinicia sola después de cada grupo, así que sirve para todos los botes.

### 2.8 Monitor

Un **monitor** es un objeto que agrupa los datos compartidos junto con los mecanismos que los protegen, de modo que los hilos solo acceden a esos datos a través de sus métodos. La clase `Dock` funciona como monitor: contiene los contadores, el mutex, los semáforos y la barrera, y los pasajeros solo la usan mediante `arrive()`, `board()`, `wait_all_aboard()`, `take_passenger_list()` y `release()`.

### 2.9 Comunicación entre hilos

Los hilos se comunican de dos formas:

- **Señales con semáforos:** cuando se forma un bote, el capitán hace `release()` en los semáforos de los grupos. Esa señal le dice a los pasajeros que esperaban: "ya puedes abordar".
- **Objetos compartidos:** todos los pasajeros usan el mismo `Dock`, el mismo bote y el mismo `Logger`. Lo que un hilo escribe (por ejemplo, su nombre en `current_boat`) lo lee otro (el capitán, con `take_passenger_list()`).

### 2.10 Deadlock (interbloqueo)

Un **deadlock** ocurre cuando uno o más hilos esperan indefinidamente por algo que nunca va a pasar. En este problema puede ocurrir si la cantidad de pasajeros no permite formar botes completos. Por ejemplo, si al final queda 1 turista solo, se queda esperando en su semáforo para siempre y el programa no termina. Para evitarlo, la cantidad de turistas y de residentes debe ser **par**, y la suma debe ser **múltiplo de 4**.

---

## 3. Algoritmo

### 3.1 Idea principal

Cada pasajero que llega actualiza el contador de su grupo y revisa si **completa un bote válido**, ya sea porque es el **4to de su grupo** o porque completa **2 + 2**. El pasajero que completa el bote se convierte en el **capitán**.

### 3.2 Pasos de cada pasajero

1. **Llega** al muelle y llama `dock.arrive(grupo)`, que toma el `mutex`.
2. Se **suma** al contador de su grupo.
3. **Revisa** si se forma un bote:
   - **Caso A (4 iguales):** si es el 4to de su grupo, hace `release(4)` en el semáforo de su grupo, reinicia su contador a 0 y es el capitán.
   - **Caso B (2 + 2):** si es el 2do de su grupo y hay 2 o más del otro grupo, hace `release(2)` en ambos semáforos, resta 2 al contador del otro grupo, reinicia el suyo y es el capitán.
   - **Si no se forma bote:** suelta el `mutex` y espera.
4. **Espera** en el semáforo de su grupo (`dock.board()`) hasta recibir permiso, y aborda.
5. **Espera en la barrera** (`dock.wait_all_aboard()`) hasta que los 4 hayan abordado.
6. **Solo el capitán:** toma la lista de pasajeros (`dock.take_passenger_list()`), rema el bote y, al final, **suelta el `mutex`** (`dock.release()`).

### 3.3 Pseudocódigo

```
mutex.acquire()
contador_de_mi_grupo += 1

si contador_de_mi_grupo == 4:
    mi_semaforo.release(4)
    contador_de_mi_grupo = 0
    soy_capitan = True
si no, si contador_de_mi_grupo == 2 y contador_del_otro >= 2:
    mi_semaforo.release(2)
    semaforo_del_otro.release(2)
    contador_del_otro -= 2
    contador_de_mi_grupo = 0
    soy_capitan = True
si no:
    mutex.release()              # el capitán NO suelta el mutex aquí

mi_semaforo.acquire()            # esperar permiso
abordar()
barrera.wait()                   # esperar a los 4

si soy_capitan:
    remar()
    mutex.release()              # ahora se puede formar el próximo bote
```

### 3.4 ¿Por qué el capitán retiene el mutex?

Este es el detalle más importante de la solución. Normalmente un hilo toma el mutex, actualiza el contador y lo suelta enseguida. El capitán, en cambio, **lo retiene hasta que los 4 pasajeros abordaron y el bote cruzó**.

Mientras el capitán tiene el mutex, ningún pasajero nuevo puede contarse ni formar otro bote. Esto garantiza la regla 4: los 4 pasajeros de un bote abordan antes que los del siguiente.

### 3.5 ¿Por qué el capitán es un pasajero?

El problema pide que **uno de los 4** pasajeros reme el bote (es un bote de remos, no hay un operador aparte). Se escoge al pasajero que **completa el grupo** porque:

| Razón | Explicación |
|---|---|
| Es el único que sabe que el bote está completo | Es quien detecta, dentro del mutex, que hay 4 iguales o 2 + 2. Los demás solo saben que están esperando. |
| Ya tiene el mutex | Necesita retenerlo hasta que todos aborden, así que le toca a él soltarlo. |
| Garantiza un solo capitán | Como solo un hilo a la vez puede estar en la sección crítica, solo uno puede ser capitán por bote. |

### 3.6 ¿Por qué nunca ocurre 3 + 1?

Los semáforos de abordaje solo se abren de dos formas: `release(4)` para un solo grupo, o `release(2)` para cada grupo. No existe ninguna parte del código que deje pasar 3 de un grupo y 1 del otro.

### 3.7 Variables `mine` y `others`

`arrive()` está escrita desde el punto de vista del pasajero que acaba de llegar:

| Variable | Significado |
|---|---|
| `mine` | Cuántos de **mi** grupo están esperando |
| `others` | Cuántos del **otro** grupo están esperando |
| `my_sem` | El semáforo de **mi** grupo |
| `other_sem` | El semáforo del **otro** grupo |

Así, las mismas reglas (`mine == 4` y `mine == 2 and others >= 2`) sirven para turistas y residentes sin repetir código. Al final, los valores se guardan de vuelta en `self.tourists_waiting` y `self.residents_waiting`.

### 3.8 Propiedades que se cumplen

| Propiedad | Por qué se cumple |
|---|---|
| Nunca hay 4 o más de un mismo grupo esperando | El 4to de un grupo siempre forma un bote. |
| Cada bote tiene exactamente 4 pasajeros | Se abren exactamente 4 permisos y la barrera espera a 4 hilos. |
| Un solo capitán por bote | Solo el hilo que completa el grupo recibe `True` de `arrive()`. |
| Los botes no se mezclan | El capitán retiene el mutex hasta que su bote cruza. |
| No hay condiciones de carrera en los contadores | Solo se modifican dentro del mutex. |

### 3.9 Verificación con pruebas

Las pruebas en `tests/test_synchronization.py` comprueban el comportamiento de `Dock.arrive()`:

| Prueba | Resultado esperado |
|---|---|
| `test_four_tourists` | 4 turistas forman un bote; el 4to es el capitán |
| `test_four_residents` | 4 residentes forman un bote; el 4to es el capitán |
| `test_two_plus_two` | 2 turistas + 2 residentes forman un bote |
| `test_three_tourists_one_resident` | 3 turistas + 1 residente **no** forman bote |
| `test_three_residents_one_tourist` | 3 residentes + 1 turista **no** forman bote |

Las 5 pruebas pasan.