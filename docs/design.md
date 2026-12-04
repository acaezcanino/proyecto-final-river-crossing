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