import os
import json
import shutil
import subprocess
from pathlib import Path
from constants import num_layout_equals
from utils.maintenance_utils import *

def maintenance_menu():

    while True:
        try:
            os.system("clear")
            print("=" * num_layout_equals)
            print("🧹 Maintenance & System  —  Autor: Manuel Portero Leiva")
            print("=" * num_layout_equals)
            print("1. Limpieza BleachBit (preview)")
            print("2. Reiniciar / apagar / suspender / bloquear")
            print("3. Listar tareas programadas")
            print("4. Crear tarea Marea (cron)")
            print("5. Eliminar tarea Marea")
            print("6. Salir")
            print("=" * num_layout_equals)
            answer = input("Selecciona accion : ")

            match answer:
                case "1":
                    bleachbit_cleaner(preview=True)
                case "2":
                    action = input("Acción (restart/shutdown/suspend/lock): ").strip()
                    system_power(action)
                case "3":
                    task_manager("list")
                case "4":
                    recipe_id = input("Introduce recipe_id: ").strip()
                    schedule = input("Introduce expresión cron (ej. 0 6 * * *): ").strip()
                    command = input("Comando a ejecutar: ").strip()
                    task_manager("create", recipe_id, schedule, command)
                case "5":
                    recipe_id = input("Introduce recipe_id: ").strip()
                    task_manager("delete", recipe_id)
                case "6":
                    print("👋 Saliendo del menú de mantenimiento...")
                    break
                case _:
                    print("❌ Seleccion no válida.")

            input("Pulsa Enter para continuar...")
        except Exception as e:
            print(f"❌ Error de seleccion: {e}")
