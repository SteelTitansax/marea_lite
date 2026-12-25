import os
import shutil
import subprocess
from pathlib import Path
from constants import num_layout_equals
from utils.antivirus_utils import *

# ------------------------
# ClamAV Menu
# ------------------------

def antivirus_menu():

    while True:
        try:
            os.system("clear")
            print("=" * num_layout_equals)
            print("🦠 ClamAV Antivirus  —  Autor: Manuel Portero Leiva")
            print("=" * num_layout_equals)
            print("1. Escaneo clamscan")
            print("2. Escaneo clamdscan")
            print("3. Estado demonio")
            print("4. Iniciar demonio")
            print("5. Detener demonio")
            print("6. Salir")
            print("=" * num_layout_equals)
            answer = input("Selecciona accion : ")

            match answer:
                case "1":
                    target = input("Ruta a escanear: ").strip()
                    clamav_scan(target, False, str(Path.home() / ".marea_lite" / "quarantine"))
                case "2":
                    target = input("Ruta a escanear: ").strip()
                    clamav_scan(target, True)
                case "3": clamav_daemon_control("status")
                case "4": clamav_daemon_control("start")
                case "5": clamav_daemon_control("stop")
                case "6": break
                case _: print("❌ Seleccion no válida.")

            input("Pulsa Enter para continuar...")
        except Exception as e:
            print(f"❌ Error de seleccion: {e}")
