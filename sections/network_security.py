import os
import ssl
import json
import time
import shutil
import socket
import hashlib
import sqlite3
import subprocess

from pathlib import Path
from datetime import datetime

from constants import num_layout_equals

from utils.network_security_utils import *


# ============================================================
# SECURITY MENU
# ============================================================

def network_security():

    while True:

        try:

            os.system("cls" if os.name == "nt" else "clear")

            print("=" * num_layout_equals)
            print("🔐 Security Tools — Autor: Manuel Portero Leiva")
            print("=" * num_layout_equals)

            print("1. Security baseline")
            print("2. File integrity")
            print("3. Permissions audit")
            print("4. Users audit")
            print("5. Login sessions")
            print("6. Password policy")
            print("7. SSH config / test")
            print("8. TLS certificate check")
            print("9. Port audit")
            print("10. Firewall manager")
            print("11. Intrusion watch")
            print("12. SSH Network Discovery")
            print("13. Salir")

            print("=" * num_layout_equals)

            answer = input("Selecciona accion: ").strip()

            match answer:

                case "1":

                    security_baseline()

                case "2":

                    file_integrity(
                        input("Ruta de archivo: ").split(",")
                    )

                case "3":

                    permissions_audit()

                case "4":

                    users_audit()

                case "5":

                    login_sessions()

                case "6":

                    password_policy_check()

                case "7":

                    ssh_manager(
                        input("Acción (show/test): ").strip()
                    )

                case "8":

                    cert_checker(
                        input("Hosts separados por coma: ").split(",")
                    )

                case "9":

                    port_audit([22, 80, 443])

                case "10":

                    firewall_manager(
                        input(
                            "Acción (status/enable/allow/deny): "
                        ).strip(),

                        input(
                            "Regla/puerto (opcional): "
                        ).strip() or None
                    )

                case "11":

                    intrusion_watch()

                case "12":

                    print("\n🔎 SSH NETWORK DISCOVERY")

                    network = input(
                        "Rango de red [192.168.1.0/24]: "
                    ).strip()

                    if not network:
                        network = "192.168.1.0/24"

                    ssh_network_discovery(network)

                case "13":

                    print("\nSaliendo de Security Tools...")
                    break

                case _:

                    print("❌ Seleccion no válida.")

            input("\nPulsa Enter para continuar...")

        except KeyboardInterrupt:

            print("\n⚠️ Operación interrumpida.")

            input("Pulsa Enter para continuar...")

        except Exception as e:

            print(f"❌ Error de seleccion: {e}")

            input("Pulsa Enter para continuar...")