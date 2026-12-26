import os
import socket
import subprocess
import shutil
import requests
from constants import num_layout_equals

# ------------------------
# Network Check
# ------------------------

def network_check(host="google.com"):

    try:
        print("🌐 Comprobación de red")
        for command_subprocess in [["ping", "-c", "4", host], ["traceroute", host], ["nslookup", host]]:
            if command_subprocess[0] == "traceroute" and not shutil.which("traceroute"):
                continue
            result = subprocess.run(command_subprocess, capture_output=True, text=True)
            print(result.stdout)
            if result.stderr:
                print(result.stderr)

        try:
            response = requests.get("https://api.ipify.org", timeout=5)
            print(f"IP pública: {response.text}")
        except requests.RequestException as e:
            print(f"❌ No se ha podido consultar la IP pública: {e}")

    except Exception as e:
        print(f"❌ Error durante la comprobación de red: {e}")


# ------------------------
# Network Interfaces
# ------------------------

def network_interfaces():

    try:
        command_subprocess = ["ip", "a"] if os.name != "nt" else ["ipconfig", "/all"]
        result = subprocess.run(command_subprocess, capture_output=True, text=True)
        print(result.stdout)

        if os.name != "nt":
            command_subprocess = ["ss", "-tulpen"]
        else:
            command_subprocess = ["netstat", "-ano"]
        result = subprocess.run(command_subprocess, capture_output=True, text=True)
        print("Puertos en escucha:")
        print(result.stdout)

    except Exception as e:
        print(f"❌ Error al consultar interfaces: {e}")


# ------------------------
# Connected Devices
# ------------------------

def connected_devices(adapter=None):

    try:
        command_subprocess = ["ip", "neigh"] if os.name != "nt" else ["arp", "-a"]
        if adapter and os.name != "nt":
            command_subprocess = ["ip", "neigh", "show", "dev", adapter]
        result = subprocess.run(command_subprocess, capture_output=True, text=True)
        print(result.stdout)

    except Exception as e:
        print(f"❌ Error al consultar dispositivos conectados: {e}")


# ------------------------
# Router Port Mapping
# ------------------------

def port_mapping(action="list", external_port=None, internal_port=None, protocol="TCP", lan_host=None):

    try:
        if action == "list":
            command_subprocess = ["upnpc", "-l"]
        elif action == "add" and external_port and internal_port and lan_host:
            command_subprocess = ["upnpc", "-a", lan_host, str(internal_port), str(external_port), protocol]
        elif action == "del" and external_port:
            command_subprocess = ["upnpc", "-d", str(external_port), protocol]
        else:
            print("❌ Parámetros de mapeo no válidos.")
            return

        if action != "list":
            answer = input("⚠️ ¿Confirmas el cambio de mapeo UPnP? (Yes/No): ")
            if answer.lower() not in ["yes", "y"]:
                print("Operación cancelada.")
                return

        result = subprocess.run(command_subprocess, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print(result.stderr)

    except Exception as e:
        print(f"❌ Error durante el mapeo de puertos: {e}")


# ------------------------
# Firewall Status
# ------------------------

def firewall_status():

    try:
        if os.name == "nt":
            command_subprocess = ["netsh", "advfirewall", "show", "allprofiles"]
        elif shutil.which("ufw"):
            command_subprocess = ["ufw", "status", "verbose"]
        elif shutil.which("nft"):
            command_subprocess = ["nft", "list", "ruleset"]
        else:
            command_subprocess = ["iptables", "-L", "-n", "-v"]

        result = subprocess.run(command_subprocess, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print(result.stderr)

    except Exception as e:
        print(f"❌ Error al consultar firewall: {e}")

