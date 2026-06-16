# -*- coding: utf-8 -*-
"""
main.py
Capa de ENTRADA/SALIDA por consola (rol EMPLEADO).

Es deliberadamente delgada: solo lee lo que escribe el usuario y muestra la
respuesta que devuelve el nucleo (maquina.procesar). Toda la logica vive en
maquina.py. Para portar el bot a Telegram se reemplazaria solo este archivo
por el manejador de mensajes de python-telegram-bot, sin tocar el nucleo.
"""

import maquina

# En consola simulamos un unico usuario. En Telegram, este id seria el
# chat_id que provee la plataforma para cada persona.
USUARIO_ID = "consola_demo"


def main():
    print("=" * 56)
    print("  Delta Sistemas - BotVacaciones (simulador por consola)")
    print("  Escribi /vacaciones para empezar, o 'salir' para cerrar.")
    print("=" * 56)
    while True:
        try:
            mensaje = input("\nTu: ")
        except (EOFError, KeyboardInterrupt):
            print("\nHasta luego!")
            break
        if mensaje.strip().lower() == "salir":
            print("Hasta luego!")
            break
        respuesta = maquina.procesar(USUARIO_ID, mensaje)
        print("Bot:", respuesta)


if __name__ == "__main__":
    main()
