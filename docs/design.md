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
 
Además, `Boat.cross()` verifica la combinación antes de cada cruce y lanza un error si fuera inválida.
 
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
 
---
 
## 4. Diseño de clases
 
### 4.1 Estructura del proyecto
 
```
proyecto-final-river-crossing/
├── main.py                     # Punto de entrada: crea los objetos y los hilos
├── simulation/
│   ├── __init__.py
│   ├── synchronization.py      # Clase Dock (el muelle, monitor)
│   ├── passenger.py            # Clase Passenger (cada pasajero es un hilo)
│   ├── boat.py                 # Clase Boat (el cruce y el conteo de viajes)
│   └── logger.py               # Clase Logger (registro seguro para hilos)
├── tests/
│   ├── test_synchronization.py
│   ├── test_boat.py
│   ├── test_logger.py
│   └── test_passenger.py
├── docs/
│   └── design.md
├── README.md
└── requirements.txt
```
 
### 4.2 Relación entre componentes
 
```
main.py
  ├── crea 1 Logger, 1 Boat y 1 Dock (compartidos)
  └── crea 24 Passenger (12 turistas y 12 residentes) y los arranca
 
Passenger (hilo) ──usa──▶ Dock     llegar, abordar, esperar en la barrera
                 ──usa──▶ Boat     solo el capitán: cruzar el río
                 ──usa──▶ Logger   registrar cada evento
Dock y Boat ─────usan──▶ Logger
```
 
Todos los pasajeros reciben **los mismos** objetos `Dock`, `Boat` y `Logger`. Así comparten el muelle, el bote y la salida.
 
### 4.3 Clase `Dock` (`synchronization.py`)
 
Es el muelle y el recurso compartido principal. Funciona como **monitor**: guarda los datos compartidos junto con los mecanismos que los protegen.
 
| Atributo | Tipo | Propósito |
|---|---|---|
| `logger` | `Logger` | Registrador compartido |
| `mutex` | `Semaphore(1)` | Protege los contadores |
| `tourists_waiting`, `residents_waiting` | `int` | Pasajeros esperando en el muelle |
| `tourist_sem`, `resident_sem` | `Semaphore(0)` | "Portones" que controlan quién aborda |
| `barrier` | `Barrier(4)` | Espera a que los 4 aborden |
| `boat_lock` | `Lock` | Protege la lista `current_boat` |
| `current_boat` | `list` | Nombres de los pasajeros del bote que se está llenando |
| `board_time` | `float` | Tiempo que tarda cada pasajero en abordar |
 
| Método | Qué hace |
|---|---|
| `arrive(kind)` | Cuenta al pasajero y revisa si se forma un bote. Devuelve `True` si es el capitán. |
| `board(kind, name)` | Espera en el semáforo de su grupo y se añade a `current_boat`. |
| `wait_all_aboard()` | Espera en la barrera. |
| `take_passenger_list()` | Solo el capitán: copia y vacía la lista del bote. |
| `release()` | Solo el capitán: suelta el mutex. |
 
### 4.4 Clase `Passenger` (`passenger.py`)
 
Cada objeto `Passenger` representa un pasajero que se ejecuta en su **propio hilo**.
 
| Atributo | Propósito |
|---|---|
| `passenger_id` | Número del pasajero (1, 2, 3…) |
| `group` | `"Tourist"` o `"Resident"` |
| `dock`, `boat`, `logger` | Referencias a los objetos compartidos |
| `thread` | El hilo (`threading.Thread`) que ejecuta `run()`. Su nombre tiene la forma `Resident-3` o `Tourist-1` |
 
| Método | Qué hace |
|---|---|
| `run()` | El ciclo de vida del pasajero (ver abajo). Es lo que ejecuta el hilo. |
| `start()` | Arranca el hilo. |
| `join()` | Espera a que el hilo termine. |
 
`Passenger` **contiene** un hilo en vez de heredar de `threading.Thread`. El nombre del hilo aparece en cada línea del registro y `Boat.cross()` lo usa para contar cuántos turistas hay en el bote.
 
**Ciclo de vida en `run()`:**
 
1. Registra que llegó al muelle.
2. Llama `dock.arrive(group)` para contarse y saber si es el capitán.
3. Llama `dock.board(group, nombre)`: espera permiso y aborda.
4. Llama `dock.wait_all_aboard()`: espera a que los 4 hayan abordado.
5. **Solo el capitán:** toma la lista de pasajeros (`take_passenger_list()`), cruza con `boat.cross()` y suelta el mutex con `dock.release()`.
 
El paso 5 usa `try / finally`: el capitán suelta el mutex **aunque `cross()` lance un error**. Sin esto, un error dejaría el mutex tomado para siempre y todos los demás pasajeros quedarían bloqueados (deadlock).
 
### 4.5 Clase `Boat` (`boat.py`)
 
Representa el bote y se encarga del **cruce**.
 
| Atributo | Propósito |
|---|---|
| `capacity` | Capacidad del bote: 4 pasajeros |
| `crossing_count` | Cantidad de cruces completados |
| `logger` | Registrador compartido |
 
| Método | Qué hace |
|---|---|
| `cross(passengers)` | Lo llama el capitán. Verifica que haya exactamente 4 pasajeros y que la combinación sea válida (4 turistas, 4 residentes o 2 + 2); si no, lanza `ValueError`. Luego suma 1 a `crossing_count` y registra el cruce. |
 
`cross()` cuenta los turistas por el nombre de cada pasajero (los que empiezan con `"Tourist"`) y calcula los residentes como el resto.
 
Esta verificación es una **segunda capa de seguridad**: el algoritmo del `Dock` ya impide que se forme un 3 + 1, y `Boat` lo comprueba otra vez antes de cada cruce. Si alguna vez llegara una combinación inválida, el programa lo reportaría con un error en vez de cruzar.
 
`Boat` no necesita un candado propio: solo el capitán llama `cross()`, y en ese momento retiene el mutex del muelle, así que nunca hay dos capitanes cruzando a la vez.
 
### 4.6 Clase `Logger` (`logger.py`)
 
Registra los eventos de la simulación. Tiene su **propio** `Lock`, para que dos hilos no escriban al mismo tiempo y las líneas no se mezclen.
 
| Método | Qué hace |
|---|---|
| `log_event(message)` | Toma su candado, obtiene la hora y el nombre del hilo actual, escribe `[hora] [hilo] mensaje` y suelta el candado |
 
Ejemplo de salida:
 
```
[22:09:31] [Tourist-8] Completed the group: 4 Tourists -> is the CAPTAIN
```
 
Incluir el nombre del hilo permite ver en el registro **qué pasajero** hizo cada acción, lo que evidencia la ejecución concurrente.
 
El `Logger` usa su propio candado y **no** el mutex del muelle. Si usara el mismo mutex, el capitán (que retiene el mutex mientras cruza) se bloquearía a sí mismo al intentar escribir: un **deadlock**.
 
### 4.7 `main.py`
 
1. Valida que `NUM_TOURISTS` y `NUM_RESIDENTS` sean pares y que su suma sea múltiplo de 4. Si no, lanza `ValueError`.
2. Crea un `Logger`, un `Boat` y un `Dock` compartidos.
3. Crea los pasajeros y los **mezcla** (`random.shuffle`) para que lleguen en orden aleatorio.
4. Arranca cada hilo con una pausa aleatoria de 4 a 8 segundos entre llegadas.
5. Espera a que todos terminen con `join()`.
6. Muestra la cantidad de cruces completados.
 
**¿Por qué arrancar todos antes de hacer `join()`?** Para que los 24 hilos estén vivos al mismo tiempo y compitan en el muelle. Si se hiciera `start()` y `join()` con cada pasajero uno por uno, el primero esperaría para siempre por un grupo que nunca se forma (deadlock), y no habría concurrencia.
 
### 4.8 ¿Por qué usar clases?
 
| Clase | Instancias | Justificación |
|---|---|---|
| `Passenger` | 24 (una por hilo) | Es una plantilla: cada pasajero tiene sus propios datos (`passenger_id`, `group`). |
| `Dock` | 1 en la simulación (una nueva en cada prueba) | Agrupa el estado compartido con su sincronización (monitor). Las pruebas crean un muelle nuevo cada vez. |
| `Boat` | 1 | Agrupa el conteo de cruces con la lógica del cruce. |
| `Logger` | 1 | Un solo registrador compartido, con su propio candado. |
 
Usar objetos compartidos en vez de variables globales evita errores al importar variables entre módulos y hace claro qué es compartido.
 
### 4.9 Hilos del programa
 
| Hilo | Cantidad | Rol |
|---|---|---|
| `Tourist-1` … `Tourist-12` | 12 | Pasajeros |
| `Resident-1` … `Resident-12` | 12 | Pasajeros |
| Hilo principal (`main.py`) | 1 | Crea y arranca los pasajeros, y espera con `join()` a que terminen |
 
En total: **24 hilos de pasajeros** más el hilo principal, por encima del mínimo de 5 que pide el proyecto.
 
---
 
## 5. Cumplimiento de los requisitos
 
| # | Requisito del profesor | Cómo se cumple |
|---|---|---|
| 1 | Uso de múltiples hilos (mínimo 5 entidades concurrentes) | 24 hilos de pasajeros (12 turistas y 12 residentes), cada uno con su propio `threading.Thread`, además del hilo principal. |
| 2 | Al menos un recurso compartido | El objeto `Dock` (contadores `tourists_waiting` y `residents_waiting`, y la lista `current_boat`), el objeto `Boat` (`crossing_count`) y la salida del `Logger`. Todos los pasajeros comparten los mismos objetos. |
| 3 | Mecanismos de sincronización | `mutex` (`Semaphore(1)`) para los contadores; semáforos `tourist_sem` y `resident_sem` para controlar quién aborda; `Barrier(4)` para esperar a los 4 pasajeros; `Lock` en `current_boat` y en el `Logger`. La clase `Dock` funciona como monitor. |
| 4 | Comunicación entre hilos o procesos | El capitán le avisa a los pasajeros que pueden abordar mediante `release()` en los semáforos. Los pasajeros escriben su nombre en `current_boat` y el capitán lo lee con `take_passenger_list()`. |
| 5 | Evidencia visual o mediante registros (logs) | El `Logger` muestra cada evento con la hora y el nombre del hilo (por ejemplo `[Tourist-8]`). Ver la sección 7. |
| 6 | Documentación técnica | Este documento (`docs/design.md`) y el `README.md`. |
 
---
 
## 6. Pruebas
 
Las pruebas se ejecutan desde la carpeta principal del proyecto con:
 
```bash
python -m pytest -v
```
 
### 6.1 Pruebas del muelle (`tests/test_synchronization.py`)
 
Prueban `Dock.arrive()` llamándolo en un orden fijo, sin hilos, para que el resultado sea siempre el mismo.
 
| Prueba | Qué comprueba | Resultado |
|---|---|---|
| `test_four_tourists` | 4 turistas forman un bote; el 4to es el capitán | VPasa |
| `test_four_residents` | 4 residentes forman un bote; el 4to es el capitán | Pasa |
| `test_two_plus_two` | 2 turistas + 2 residentes forman un bote | Pasa |
| `test_three_tourists_one_resident` | 3 turistas + 1 residente **no** forman bote | Pasa |
| `test_three_residents_one_tourist` | 3 residentes + 1 turista **no** forman bote | Pasa |
 
### 6.2 Pruebas del bote, los pasajeros y el registrador
 
| Archivo | Qué comprueba | Resultado |
|---|---|---|
| `tests/test_boat.py` (6 pruebas) | Creación del bote (capacidad 4, 0 cruces); un cruce válido 2 + 2; que rechaza grupos de 3 y de 5 con `ValueError`; que rechaza la combinación 3 + 1 con `ValueError`; que `crossing_count` aumenta con cada cruce | Pasan |
| `tests/test_passenger.py` (7 pruebas) | Creación de turistas y residentes; que cada pasajero tiene un hilo con nombre como `Resident-1`; que al llegar registra su llegada y llama `dock.arrive()`; que el capitán toma la lista, cruza y suelta el mutex; que un pasajero que no es capitán no hace ninguna de esas tres cosas | Pasan |
| `tests/test_logger.py` (2 pruebas) | Que el `Logger` se crea con su propio candado; que `log_event()` escribe el mensaje con el formato entre corchetes | Pasan |
 
Las pruebas de `Passenger` usan `MagicMock` para reemplazar el muelle, el bote y el registrador por objetos falsos. Así se prueba la lógica del pasajero por separado, sin que el hilo se quede esperando por un grupo completo.
 
En total, el proyecto tiene **20 pruebas** y todas pasan.
 
### 6.3 Prueba de la simulación completa
 
Se ejecutó `python main.py` varias veces. En cada ejecución, el orden de llegada fue distinto, todos los pasajeros cruzaron, se completaron 6 cruces y nunca se formó un bote inválido.
 
### 6.4 ¿Siempre cruzan todos?
 
Sí, siempre que la cantidad de turistas y de residentes sea par y la suma sea múltiplo de 4:
 
- Cada bote saca un número **par** de cada grupo (4 + 0, 0 + 4 o 2 + 2), así que la cantidad que espera de cada grupo se mantiene par.
- Al final, cada grupo tiene menos de 4 esperando (el 4to siempre forma un bote) y un número par, o sea, **0 o 2**.
- Si ambos grupos tuvieran 2, el último en llegar habría formado un bote 2 + 2. Si solo uno tuviera 2, el total sería 2, que no es múltiplo de 4.
- Por lo tanto, ambos grupos terminan en **0**: todos cruzan.
 
Esto se verificó además simulando la lógica de `arrive()` con **todas** las órdenes de llegada posibles para configuraciones válidas de hasta 12 turistas y 12 residentes (3,175,562 órdenes), sin ninguna falla.
 
---
 
## 7. Ejemplo del registro (logs)
 
Registro completo de una ejecución real con 12 turistas y 12 residentes:
 
```
[22:08:22] [MainThread] Starting the River Crossing simulation.
[22:08:26] [Resident-4] Passenger 4 (Resident) has arrived.
[22:08:26] [Resident-4] Waits at the dock (tourists=0, residents=1)
[22:08:31] [Resident-6] Passenger 6 (Resident) has arrived.
[22:08:31] [Resident-6] Waits at the dock (tourists=0, residents=2)
[22:08:35] [Tourist-7] Passenger 7 (Tourist) has arrived.
[22:08:35] [Tourist-7] Waits at the dock (tourists=1, residents=2)
[22:08:39] [Resident-1] Passenger 1 (Resident) has arrived.
[22:08:39] [Resident-1] Waits at the dock (tourists=1, residents=3)
[22:08:45] [Tourist-5] Passenger 5 (Tourist) has arrived.
[22:08:45] [Tourist-5] Completed the group: 2 Tourists + 2 Residents -> is the CAPTAIN
[22:08:46] [Tourist-5] Boards the boat (1/4)
[22:08:46] [Resident-6] Boards the boat (3/4)
[22:08:46] [Resident-4] Boards the boat (4/4)
[22:08:46] [Tourist-7] Boards the boat (2/4)
[22:08:46] [Tourist-5] Boat is crossing with: Tourist-5, Tourist-7, Resident-6, Resident-4
[22:08:46] [Tourist-5] Crossing #1 completed.
[22:08:50] [Resident-12] Passenger 12 (Resident) has arrived.
[22:08:50] [Resident-12] Waits at the dock (tourists=0, residents=2)
[22:08:55] [Tourist-11] Passenger 11 (Tourist) has arrived.
[22:08:55] [Tourist-11] Waits at the dock (tourists=1, residents=2)
[22:09:01] [Resident-10] Passenger 10 (Resident) has arrived.
[22:09:01] [Resident-10] Waits at the dock (tourists=1, residents=3)
[22:09:08] [Resident-8] Passenger 8 (Resident) has arrived.
[22:09:08] [Resident-8] Completed the group: 4 Residents -> is the CAPTAIN
[22:09:08] [Resident-12] Boards the boat (1/4)
[22:09:08] [Resident-8] Boards the boat (2/4)
[22:09:08] [Resident-1] Boards the boat (4/4)
[22:09:08] [Resident-10] Boards the boat (3/4)
[22:09:08] [Resident-8] Boat is crossing with: Resident-12, Resident-8, Resident-10, Resident-1
[22:09:08] [Resident-8] Crossing #2 completed.
[22:09:14] [Tourist-6] Passenger 6 (Tourist) has arrived.
[22:09:14] [Tourist-6] Waits at the dock (tourists=2, residents=0)
[22:09:20] [Resident-3] Passenger 3 (Resident) has arrived.
[22:09:20] [Resident-3] Waits at the dock (tourists=2, residents=1)
[22:09:25] [Tourist-9] Passenger 9 (Tourist) has arrived.
[22:09:25] [Tourist-9] Waits at the dock (tourists=3, residents=1)
[22:09:31] [Tourist-8] Passenger 8 (Tourist) has arrived.
[22:09:31] [Tourist-8] Completed the group: 4 Tourists -> is the CAPTAIN
[22:09:31] [Tourist-9] Boards the boat (1/4)
[22:09:31] [Tourist-6] Boards the boat (2/4)
[22:09:31] [Tourist-11] Boards the boat (4/4)
[22:09:31] [Tourist-8] Boards the boat (3/4)
[22:09:31] [Tourist-8] Boat is crossing with: Tourist-9, Tourist-6, Tourist-8, Tourist-11
[22:09:31] [Tourist-8] Crossing #3 completed.
[22:09:38] [Tourist-3] Passenger 3 (Tourist) has arrived.
[22:09:38] [Tourist-3] Waits at the dock (tourists=1, residents=1)
[22:09:45] [Resident-5] Passenger 5 (Resident) has arrived.
[22:09:45] [Resident-5] Waits at the dock (tourists=1, residents=2)
[22:09:49] [Resident-2] Passenger 2 (Resident) has arrived.
[22:09:49] [Resident-2] Waits at the dock (tourists=1, residents=3)
[22:09:54] [Resident-9] Passenger 9 (Resident) has arrived.
[22:09:54] [Resident-9] Completed the group: 4 Residents -> is the CAPTAIN
[22:09:54] [Resident-3] Boards the boat (1/4)
[22:09:54] [Resident-9] Boards the boat (2/4)
[22:09:54] [Resident-2] Boards the boat (4/4)
[22:09:54] [Resident-5] Boards the boat (3/4)
[22:09:54] [Resident-9] Boat is crossing with: Resident-3, Resident-9, Resident-5, Resident-2
[22:09:54] [Resident-9] Crossing #4 completed.
[22:10:01] [Tourist-1] Passenger 1 (Tourist) has arrived.
[22:10:01] [Tourist-1] Waits at the dock (tourists=2, residents=0)
[22:10:05] [Tourist-2] Passenger 2 (Tourist) has arrived.
[22:10:05] [Tourist-2] Waits at the dock (tourists=3, residents=0)
[22:10:10] [Tourist-4] Passenger 4 (Tourist) has arrived.
[22:10:10] [Tourist-4] Completed the group: 4 Tourists -> is the CAPTAIN
[22:10:10] [Tourist-4] Boards the boat (1/4)
[22:10:10] [Tourist-1] Boards the boat (2/4)
[22:10:10] [Tourist-2] Boards the boat (3/4)
[22:10:10] [Tourist-3] Boards the boat (4/4)
[22:10:10] [Tourist-4] Boat is crossing with: Tourist-4, Tourist-1, Tourist-2, Tourist-3
[22:10:10] [Tourist-4] Crossing #5 completed.
[22:10:15] [Resident-7] Passenger 7 (Resident) has arrived.
[22:10:15] [Resident-7] Waits at the dock (tourists=0, residents=1)
[22:10:21] [Resident-11] Passenger 11 (Resident) has arrived.
[22:10:21] [Resident-11] Waits at the dock (tourists=0, residents=2)
[22:10:26] [Tourist-12] Passenger 12 (Tourist) has arrived.
[22:10:26] [Tourist-12] Waits at the dock (tourists=1, residents=2)
[22:10:32] [Tourist-10] Passenger 10 (Tourist) has arrived.
[22:10:32] [Tourist-10] Completed the group: 2 Tourists + 2 Residents -> is the CAPTAIN
[22:10:32] [Resident-7] Boards the boat (1/4)
[22:10:32] [Tourist-12] Boards the boat (2/4)
[22:10:32] [Tourist-10] Boards the boat (3/4)
[22:10:32] [Resident-11] Boards the boat (4/4)
[22:10:32] [Tourist-10] Boat is crossing with: Resident-7, Tourist-12, Tourist-10, Resident-11
[22:10:32] [Tourist-10] Crossing #6 completed.
[22:10:32] [MainThread] Simulation completed.
[22:10:32] [MainThread] Total successful crossings: 6
```
 
### 7.1 Qué muestra este registro
 
| Observación | Concepto que demuestra |
|---|---|
| Los pasajeros llegan en un orden aleatorio (`Resident-4`, `Resident-6`, `Tourist-7`, `Resident-1`…) | Concurrencia: cada hilo avanza por su cuenta |
| Se formaron los 3 tipos de bote: 2 + 2 (cruces #1 y #6), 4 residentes (cruces #2 y #4) y 4 turistas (cruces #3 y #5) | El algoritmo maneja todas las combinaciones válidas |
| Hubo cuatro momentos con 3 de un grupo y 1 del otro esperando (22:08:39, 22:09:01, 22:09:25 y 22:09:49), y en ninguno salió un bote | La combinación prohibida 3 + 1 nunca se forma |
| A las 22:08:45, `Tourist-5` formó un 2 + 2 y se llevó a 2 de los 3 residentes. `Resident-1` se quedó esperando y cruzó en el bote siguiente (#2) | Un pasajero puede esperar más de un bote; nadie se pierde |
| El capitán (`Tourist-5`, `Resident-8`, `Tourist-8`, `Resident-9`, `Tourist-4`, `Tourist-10`) es siempre el pasajero que completó el grupo | Un solo capitán por bote |
| El capitán cruza solo después de que los 4 abordaron | La barrera espera a los 4 pasajeros |
| Las líneas de abordaje a veces salen fuera de orden (por ejemplo `1/4`, `3/4`, `4/4`, `2/4` en el cruce #1) | Cada hilo toma su asiento y luego escribe su línea por separado; el sistema operativo decide qué hilo corre primero |
| Ningún pasajero nuevo se cuenta mientras un bote está abordando | El capitán retiene el mutex hasta cruzar |
| Al final: 6 cruces completados, 24 pasajeros | Ningún pasajero se perdió ni cruzó dos veces |
 
Como el orden de llegada es aleatorio, cada ejecución produce un registro distinto, pero las reglas siempre se cumplen.
 
---
 
## 8. Ejecución y conclusión
 
### 8.1 Requisitos
 
- Python 3.9 o más reciente (se usa `Semaphore.release(n)`).
- `pytest` para las pruebas: `pip install pytest`.
 
### 8.2 Cómo ejecutarlo
 
Desde la carpeta principal del proyecto:
 
```bash
python main.py            # ejecutar la simulación
python -m pytest -v       # ejecutar las pruebas
```
 
La cantidad de turistas y residentes se cambia en `NUM_TOURISTS` y `NUM_RESIDENTS`, al principio de `main.py`. Ambos números deben ser pares y su suma múltiplo de 4; si no, el programa lanza un error (`ValueError`) y no arranca.
 
Con la configuración actual (12 turistas, 12 residentes y pausas de 4 a 8 segundos entre llegadas), una ejecución tarda alrededor de 2 minutos.
 
### 8.3 Conclusión
 
Este proyecto implementa el problema River Crossing con hilos de Python. Cada pasajero es un hilo independiente que llega en un momento aleatorio, y la clase `Dock` coordina a todos mediante un mutex, dos semáforos y una barrera. El detalle clave de la solución es que el capitán retiene el mutex hasta que su bote cruza, lo que impide que los botes se mezclen.
 
Las pruebas y los registros muestran que el programa siempre cumple las reglas: los botes salen con exactamente 4 pasajeros, solo en combinaciones válidas, con un solo capitán, y todos los pasajeros cruzan. El proyecto demuestra en la práctica los conceptos del curso: hilos, concurrencia, recursos compartidos, condiciones de carrera, exclusión mutua, semáforos, barreras, monitores y comunicación entre hilos.
 