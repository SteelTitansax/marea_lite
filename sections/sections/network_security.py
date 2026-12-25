import os
import socket
import subprocess
import shutil
import requests
from constants import num_layout_equals
from utils.network_security_utils import *
# ------------------------
# Network Security Menu
# ------------------------

def network_security():

    while True:
        try:
            os.system("clear")
            print("=" * num_layout_equals)
            print("🌐 Network Security  —  Autor: Manuel Portero Leiva")
            print("=" * num_layout_equals)
            print("1. Comprobación de red")
            print("2. Interfaces y puertos en escucha")
            print("3. Dispositivos conectados")
            print("4. Mapeo de puertos UPnP")
            print("5. Estado firewall local")
            print("6. Volver")
            print("=" * num_layout_equals)
            answer = input("Selecciona accion : ")

            match answer:
                case "1":
                    host = input("Introduce host (google.com): ").strip() or "google.com"
                    network_check(host)
                case "2":
                    network_interfaces()
                case "3":
                    adapter = input("Introduce interfaz (opcional): ").strip() or None
                    connected_devices(adapter)
                case "4":
                    action = input("Acción (list/add/del): ").strip()
                    if action == "add":
                        external_port = input("Puerto externo: ").strip()
                        internal_port = input("Puerto interno: ").strip()
                        lan_host = input("IP del dispositivo: ").strip()
                        port_mapping(action, external_port, internal_port, "TCP", lan_host)
                    elif action == "del":
                        external_port = input("Puerto externo: ").strip()
                        port_mapping(action, external_port)
                    else:
                        port_mapping("list")
                case "5":
                    firewall_status()
                case "6":
                    break
                case _:
                    print("❌ Seleccion no válida.")

            input("Pulsa Enter para continuar...")
        except Exception as e:
            print(f"❌ Error de seleccion: {e}")