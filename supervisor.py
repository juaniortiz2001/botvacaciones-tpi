# -*- coding: utf-8 -*-
"""
supervisor.py
Herramienta de consola para el rol SUPERVISOR (el carril Supervisor del BPMN).

Lista las solicitudes PENDIENTES y permite APROBAR o RECHAZAR cada una.
Esto resuelve la COMPUERTA 2 del proceso (?Aprueba?). Cuando el empleado
vuelva a escribirle al bot, este leera el nuevo estado y le notificara.

Se separa del bot del empleado a proposito: son dos actores distintos del
proceso, igual que en el diagrama BPMN.
"""

import db


def main():
    print("=" * 50)
    print("  Delta Sistemas - Panel del SUPERVISOR")
    print("=" * 50)

    pendientes = db.listar_pendientes()
    if not pendientes:
        print("\nNo hay solicitudes pendientes.")
        return

    for sol in pendientes:
        emp = db.get_empleado(sol["legajo"])
        nombre = emp["nombre"] if emp else "(desconocido)"
        print(f"\nSolicitud #{sol['id_solicitud']} - {nombre} (legajo {sol['legajo']})")
        print(f"  Desde {sol['fecha_inicio']} hasta {sol['fecha_fin']} "
              f"({sol['dias_solicitados']} dias)")
        print(f"  Generada: {sol['fecha_solicitud']}")

        decision = input("  Aprobar (a) / Rechazar (r) / Saltar (s)? ").strip().lower()
        if decision == "a":
            db.resolver_solicitud(sol["id_solicitud"], aprobada=True)
            print("  -> APROBADA.")
        elif decision == "r":
            motivo = input("  Motivo del rechazo: ").strip()
            db.resolver_solicitud(sol["id_solicitud"], aprobada=False, motivo=motivo)
            print("  -> RECHAZADA.")
        else:
            print("  -> Sin cambios.")


if __name__ == "__main__":
    main()
