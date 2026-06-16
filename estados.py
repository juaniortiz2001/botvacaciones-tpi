# -*- coding: utf-8 -*-
"""
estados.py
Definicion de los estados de la maquina de estados del bot.
Cada estado se corresponde con un punto del diagrama BPMN / del diagrama
de maquina de estados entregado en el informe.
"""

IDLE = "IDLE"                       # Sin conversacion activa
ESP_LEGAJO = "ESP_LEGAJO"           # Espera el legajo del empleado
ESP_FECHA_INICIO = "ESP_FECHA_INICIO"   # Espera la fecha de inicio
ESP_FECHA_FIN = "ESP_FECHA_FIN"     # Espera la fecha de fin
ESP_CONFIRMA = "ESP_CONFIRMA"       # Espera confirmacion (si/no)
PENDIENTE = "PENDIENTE"             # Solicitud registrada, espera al supervisor
CERRADO = "CERRADO"                 # Solicitud resuelta (aprobada/rechazada)

# Estados de una SOLICITUD (no confundir con los estados de la conversacion)
SOL_PENDIENTE = "PENDIENTE"
SOL_APROBADA = "APROBADA"
SOL_RECHAZADA = "RECHAZADA"
