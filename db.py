# -*- coding: utf-8 -*-
"""
db.py
Capa de PERSISTENCIA del bot. Simula la base de datos con tres archivos CSV
(que se abren directamente con Excel) en la carpeta /data:

    - empleados.csv   -> datos maestros de los empleados
    - solicitudes.csv -> solicitudes de vacaciones (datos transaccionales)
    - sesiones.csv    -> estado de cada conversacion (la "memoria" del bot)

Toda lectura/escritura de datos pasa por aca. Esto mantiene la logica de
negocio (maquina.py) separada de COMO se guardan los datos: si manana se
quisiera usar una base SQL real, solo habria que reescribir este archivo.
"""

import csv
import json
import os
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
EMPLEADOS = os.path.join(DATA_DIR, "empleados.csv")
SOLICITUDES = os.path.join(DATA_DIR, "solicitudes.csv")
SESIONES = os.path.join(DATA_DIR, "sesiones.csv")


# ----------------------------- EMPLEADOS -----------------------------
def get_empleado(legajo):
    """Devuelve el empleado (dict) o None si el legajo no existe."""
    for fila in _leer_todo(EMPLEADOS):
        if fila["legajo"] == str(legajo):
            fila["dias_disponibles"] = int(fila["dias_disponibles"])
            return fila
    return None


def actualizar_saldo(legajo, nuevo_saldo):
    """Actualiza los dias disponibles de un empleado (regla de negocio)."""
    filas = _leer_todo(EMPLEADOS)
    for fila in filas:
        if fila["legajo"] == str(legajo):
            fila["dias_disponibles"] = str(nuevo_saldo)
    _escribir_todo(EMPLEADOS, filas)


# ----------------------------- SOLICITUDES -----------------------------
def crear_solicitud(legajo, fecha_inicio, fecha_fin, dias):
    """Crea una solicitud en estado PENDIENTE y devuelve su id."""
    filas = _leer_todo(SOLICITUDES)
    nuevo_id = 1 + max([int(f["id_solicitud"]) for f in filas], default=0)
    filas.append({
        "id_solicitud": str(nuevo_id),
        "legajo": str(legajo),
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "dias_solicitados": str(dias),
        "estado": "PENDIENTE",
        "fecha_solicitud": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "motivo_rechazo": "",
    })
    _escribir_todo(SOLICITUDES, filas)
    return nuevo_id


def get_solicitud(id_solicitud):
    for fila in _leer_todo(SOLICITUDES):
        if fila["id_solicitud"] == str(id_solicitud):
            return fila
    return None


def listar_pendientes():
    return [f for f in _leer_todo(SOLICITUDES) if f["estado"] == "PENDIENTE"]


def resolver_solicitud(id_solicitud, aprobada, motivo=""):
    """Marca una solicitud como APROBADA o RECHAZADA."""
    filas = _leer_todo(SOLICITUDES)
    for fila in filas:
        if fila["id_solicitud"] == str(id_solicitud):
            fila["estado"] = "APROBADA" if aprobada else "RECHAZADA"
            fila["motivo_rechazo"] = "" if aprobada else motivo
    _escribir_todo(SOLICITUDES, filas)


# ----------------------- SESIONES (memoria del bot) -----------------------
def get_sesion(usuario_id):
    """Devuelve (estado_actual, datos_temporales). Si no existe -> IDLE."""
    for fila in _leer_todo(SESIONES):
        if fila["usuario_id"] == str(usuario_id):
            datos = json.loads(fila["datos_temporales"]) if fila["datos_temporales"] else {}
            return fila["estado_actual"], datos
    return "IDLE", {}


def guardar_sesion(usuario_id, estado, datos):
    filas = _leer_todo(SESIONES)
    encontrada = False
    for fila in filas:
        if fila["usuario_id"] == str(usuario_id):
            fila["estado_actual"] = estado
            fila["datos_temporales"] = json.dumps(datos, ensure_ascii=False)
            encontrada = True
    if not encontrada:
        filas.append({
            "usuario_id": str(usuario_id),
            "estado_actual": estado,
            "datos_temporales": json.dumps(datos, ensure_ascii=False),
        })
    _escribir_todo(SESIONES, filas)


# ----------------------------- Helpers internos -----------------------------
def _leer_todo(ruta):
    with open(ruta, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _escribir_todo(ruta, filas):
    if not filas:
        return
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        writer.writeheader()
        writer.writerows(filas)
