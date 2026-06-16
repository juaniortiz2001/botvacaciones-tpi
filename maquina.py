# -*- coding: utf-8 -*-
"""
maquina.py
NUCLEO del bot: la maquina de estados y las reglas de negocio.

La funcion principal es procesar(usuario_id, mensaje) -> texto_respuesta.
Es una funcion PURA respecto de la interfaz: no usa print() ni input().
Recibe un mensaje de texto y devuelve la respuesta del bot. Por eso el mismo
nucleo sirve para la consola (main.py) o, sin cambios, para Telegram/WhatsApp:
solo cambia la capa que entrega los mensajes.

Cada bloque 'if estado == ...' implementa un estado del diagrama de maquina
de estados, y cada transicion replica una flecha del BPMN (coherencia
estructural: el diagrama es el contrato y este codigo lo ejecuta).
"""

from datetime import datetime, date

import db
import estados as E


# ----------------------------- Reglas de negocio -----------------------------
def dias_por_antiguedad(fecha_ingreso):
    """Dias de vacaciones segun el Art. 150 de la Ley de Contrato de Trabajo
    (Ley 20.744), en funcion de la antiguedad en anios."""
    ingreso = datetime.strptime(fecha_ingreso, "%d/%m/%Y").date()
    anios = (date.today() - ingreso).days // 365
    if anios <= 5:
        return 14
    elif anios <= 10:
        return 21
    elif anios <= 20:
        return 28
    return 35


def parsear_fecha(texto):
    """Devuelve un date si el texto es DD/MM/AAAA valido, o None."""
    try:
        return datetime.strptime(texto.strip(), "%d/%m/%Y").date()
    except (ValueError, AttributeError):
        return None


def contar_dias_corridos(inicio, fin):
    """Dias corridos, inclusive ambos extremos (criterio Art. 150 LCT)."""
    return (fin - inicio).days + 1


# ----------------------------- Maquina de estados -----------------------------
def procesar(usuario_id, mensaje):
    """Procesa un mensaje del usuario y devuelve la respuesta del bot."""
    mensaje = (mensaje or "").strip()
    estado, datos = db.get_sesion(usuario_id)

    # --- Comando global para empezar / reiniciar ---
    if mensaje.lower() in ("/vacaciones", "/start", "/inicio"):
        db.guardar_sesion(usuario_id, E.ESP_LEGAJO, {})
        return ("Hola, soy el bot de vacaciones de Delta Sistemas.\n"
                "Para empezar, ingresa tu numero de legajo:")

    # ------------------------------- IDLE -------------------------------
    if estado == E.IDLE:
        return ("No hay ninguna solicitud en curso.\n"
                "Escribi /vacaciones para iniciar un pedido de vacaciones.")

    # ---------------------------- ESP_LEGAJO ----------------------------
    if estado == E.ESP_LEGAJO:
        empleado = db.get_empleado(mensaje)
        if empleado is None:  # CAMINO INFELIZ: legajo inexistente
            return ("No encontre ese legajo en el sistema. "
                    "Reviselo e ingreselo de nuevo (ej: 1024):")
        datos = {
            "legajo": empleado["legajo"],
            "nombre": empleado["nombre"],
            "saldo": empleado["dias_disponibles"],
        }
        db.guardar_sesion(usuario_id, E.ESP_FECHA_INICIO, datos)
        return (f"Hola {empleado['nombre']}! Tenes {empleado['dias_disponibles']} "
                f"dias disponibles.\nIngresa la FECHA DE INICIO (DD/MM/AAAA):")

    # ------------------------- ESP_FECHA_INICIO -------------------------
    if estado == E.ESP_FECHA_INICIO:
        f_ini = parsear_fecha(mensaje)
        if f_ini is None:  # CAMINO INFELIZ: formato invalido
            return "Formato invalido. Usa DD/MM/AAAA (ej: 01/07/2026). Reintenta:"
        if f_ini < date.today():  # CAMINO INFELIZ: fecha pasada
            return "La fecha de inicio no puede ser anterior a hoy. Reintenta:"
        datos["fecha_inicio"] = f_ini.strftime("%d/%m/%Y")
        db.guardar_sesion(usuario_id, E.ESP_FECHA_FIN, datos)
        return "Perfecto. Ahora ingresa la FECHA DE FIN (DD/MM/AAAA):"

    # -------------------------- ESP_FECHA_FIN ---------------------------
    if estado == E.ESP_FECHA_FIN:
        f_fin = parsear_fecha(mensaje)
        if f_fin is None:  # CAMINO INFELIZ: formato invalido
            return "Formato invalido. Usa DD/MM/AAAA (ej: 10/07/2026). Reintenta:"
        f_ini = parsear_fecha(datos["fecha_inicio"])
        if f_fin < f_ini:  # CAMINO INFELIZ: fin anterior al inicio
            return "La fecha de fin no puede ser anterior a la de inicio. Reintenta:"

        dias = contar_dias_corridos(f_ini, f_fin)

        # ===== COMPUERTA 1: saldo suficiente? =====
        if dias > datos["saldo"]:
            db.guardar_sesion(usuario_id, E.ESP_FECHA_INICIO, datos)
            return (f"Estas pidiendo {dias} dias pero tu saldo es de {datos['saldo']}.\n"
                    f"Ingresa una nueva FECHA DE INICIO para reintentar:")

        datos["fecha_fin"] = f_fin.strftime("%d/%m/%Y")
        datos["dias"] = dias
        db.guardar_sesion(usuario_id, E.ESP_CONFIRMA, datos)
        return (f"Resumen de tu solicitud:\n"
                f"  - Desde: {datos['fecha_inicio']}\n"
                f"  - Hasta: {datos['fecha_fin']}\n"
                f"  - Dias: {dias} (saldo: {datos['saldo']})\n"
                f"Confirmas el pedido? (si / no)")

    # --------------------------- ESP_CONFIRMA ---------------------------
    if estado == E.ESP_CONFIRMA:
        rta = mensaje.lower()
        if rta in ("si", "s", "sí"):
            id_sol = db.crear_solicitud(
                datos["legajo"], datos["fecha_inicio"], datos["fecha_fin"], datos["dias"])
            datos["id_solicitud"] = id_sol
            db.guardar_sesion(usuario_id, E.PENDIENTE, datos)
            return (f"Listo! Tu solicitud #{id_sol} quedo registrada y fue enviada "
                    f"a tu supervisor para aprobacion.\n"
                    f"Escribi cualquier cosa para consultar el estado.")
        if rta in ("no", "n"):
            db.guardar_sesion(usuario_id, E.IDLE, {})
            return "Solicitud cancelada. Escribi /vacaciones para empezar de nuevo."
        # CAMINO INFELIZ: respuesta que no es si/no
        return "No entendi. Por favor responde 'si' o 'no':"

    # ---------------------------- PENDIENTE -----------------------------
    if estado == E.PENDIENTE:
        sol = db.get_solicitud(datos["id_solicitud"])
        if sol["estado"] == E.SOL_PENDIENTE:
            return ("Tu solicitud sigue PENDIENTE de aprobacion por el supervisor. "
                    "Te aviso apenas haya novedades.")
        if sol["estado"] == E.SOL_APROBADA:
            # COMPUERTA 2 (resuelta por el supervisor): aprobada -> descuenta saldo
            emp = db.get_empleado(datos["legajo"])
            db.actualizar_saldo(datos["legajo"], emp["dias_disponibles"] - int(sol["dias_solicitados"]))
            db.guardar_sesion(usuario_id, E.CERRADO, {})
            return (f"Tu solicitud #{sol['id_solicitud']} fue APROBADA. "
                    f"Se descontaron {sol['dias_solicitados']} dias de tu saldo. "
                    f"Buenas vacaciones!")
        # rechazada
        db.guardar_sesion(usuario_id, E.CERRADO, {})
        return (f"Tu solicitud #{sol['id_solicitud']} fue RECHAZADA. "
                f"Motivo: {sol['motivo_rechazo'] or 'sin especificar'}.")

    # ----------------------------- CERRADO ------------------------------
    if estado == E.CERRADO:
        db.guardar_sesion(usuario_id, E.IDLE, {})
        return "Proceso finalizado. Escribi /vacaciones para iniciar un nuevo pedido."

    # Estado desconocido (no deberia ocurrir): se reinicia por seguridad
    db.guardar_sesion(usuario_id, E.IDLE, {})
    return "Algo salio mal. Reiniciamos: escribi /vacaciones."
