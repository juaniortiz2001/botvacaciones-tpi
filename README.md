# Delta Sistemas — BotVacaciones

Bot que automatiza la **solicitud y aprobación de vacaciones** de una empresa
(proceso administrativo modelado con **BPMN 2.0**). Implementa una **máquina de
estados** con persistencia en CSV y manejo de errores de entrada (camino infeliz).

Trabajo Práctico Integrador — Organización Empresarial (TUP, UTN).

---

## Requisitos

- **Python 3.8 o superior**. No usa librerías externas (solo la biblioteca estándar).

Verificá tu versión con:

```bash
python --version
```

---

## Cómo correrlo

El proyecto tiene **dos puntos de entrada**, que representan los dos actores del
proceso (los dos carriles del BPMN):

### 1) El empleado (pide vacaciones)

```bash
python main.py
```

Luego seguí la conversación. Comandos / entradas típicas:

1. `/vacaciones` — inicia el pedido
2. Tu **legajo** (probá con `1024`, `2087` o `3150`)
3. **Fecha de inicio** en formato `DD/MM/AAAA`
4. **Fecha de fin** en formato `DD/MM/AAAA`
5. `si` para confirmar el pedido

Escribí `salir` para cerrar.

### 2) El supervisor (aprueba o rechaza)

En otra terminal:

```bash
python supervisor.py
```

Lista las solicitudes **pendientes** y permite **aprobar** (`a`) o **rechazar** (`r`).
Cuando el empleado vuelva a escribirle al bot, este le notificará el resultado.

---

## Demo sugerida (para la defensa)

1. `python main.py` → `/vacaciones` → `1024` → `01/07/2026` → `10/07/2026` → `si`
2. `python supervisor.py` → aprobar la solicitud
3. Volver a `main.py` y escribir cualquier mensaje → el bot informa **APROBADA**
   y descuenta los días del saldo.

Probá también los **caminos infelices**: un legajo inexistente (`9999`), una fecha
mal escrita (`ayer`), una fecha de fin anterior a la de inicio, o pedir más días
que el saldo disponible.

---

## Estructura del proyecto

```
botvacaciones/
├── main.py          # Capa de I/O por consola (rol Empleado)
├── supervisor.py    # Panel del supervisor (compuerta de aprobación)
├── maquina.py       # NÚCLEO: máquina de estados + reglas de negocio
├── db.py            # Capa de persistencia (lectura/escritura CSV)
├── estados.py       # Constantes de los estados
└── data/
    ├── empleados.csv     # Datos maestros
    ├── solicitudes.csv   # Solicitudes (transaccional)
    └── sesiones.csv      # Estado de cada conversación (memoria del bot)
```

## Arquitectura

El código está **desacoplado**: la lógica del proceso vive en `maquina.py`
(función `procesar(usuario_id, mensaje)`), que no depende de la consola. La capa
de entrada/salida (`main.py`) es intercambiable. **Para portar el bot a Telegram**
bastaría con reemplazar `main.py` por un manejador de `python-telegram-bot`
que llame a `maquina.procesar()`, sin tocar el núcleo ni la base de datos.

## Reglas de negocio

- Días de vacaciones según **Art. 150 de la Ley de Contrato de Trabajo (Ley 20.744)**:
  14 días (hasta 5 años de antigüedad), 21 (5–10), 28 (10–20) y 35 (más de 20).
- Una solicitud solo puede aprobarse si los días pedidos ≤ saldo disponible (Compuerta 1).
- Al aprobarse, se descuentan los días del saldo del empleado (Compuerta 2).
