import os
import re
import socket
import subprocess
import shutil
import requests
import ipaddress

from concurrent.futures import ThreadPoolExecutor, as_completed
from constants import num_layout_equals


# ============================================================
# NETWORK CHECK
# ============================================================

def network_check(host="google.com"):

    try:
        print("🌐 Comprobación de red")

        commands = [
            ["ping", "-c", "4", host]
            if os.name != "nt"
            else ["ping", "-n", "4", host],

            ["nslookup", host]
        ]

        if os.name != "nt" and shutil.which("traceroute"):
            commands.insert(1, ["traceroute", host])

        for command_subprocess in commands:

            try:
                result = subprocess.run(
                    command_subprocess,
                    capture_output=True,
                    text=True,
                    timeout=30
                )

                print(result.stdout)

                if result.stderr:
                    print(result.stderr)

            except subprocess.SubprocessError as e:
                print(f"❌ Error ejecutando comando: {e}")

        try:
            response = requests.get(
                "https://api.ipify.org",
                timeout=5
            )

            print(f"IP pública: {response.text}")

        except requests.RequestException as e:
            print(f"❌ No se ha podido consultar la IP pública: {e}")

    except Exception as e:
        print(f"❌ Error durante la comprobación de red: {e}")


# ============================================================
# NETWORK INTERFACES
# ============================================================

def network_interfaces():

    try:

        command_subprocess = (
            ["ip", "a"]
            if os.name != "nt"
            else ["ipconfig", "/all"]
        )

        result = subprocess.run(
            command_subprocess,
            capture_output=True,
            text=True
        )

        print(result.stdout)

        command_subprocess = (
            ["ss", "-tulpen"]
            if os.name != "nt"
            else ["netstat", "-ano"]
        )

        result = subprocess.run(
            command_subprocess,
            capture_output=True,
            text=True
        )

        print("Puertos en escucha:")
        print(result.stdout)

    except Exception as e:
        print(f"❌ Error al consultar interfaces: {e}")


# ============================================================
# CONNECTED DEVICES
# ============================================================

def connected_devices(adapter=None):

    try:

        command_subprocess = (
            ["ip", "neigh"]
            if os.name != "nt"
            else ["arp", "-a"]
        )

        if adapter and os.name != "nt":

            command_subprocess = [
                "ip",
                "neigh",
                "show",
                "dev",
                adapter
            ]

        result = subprocess.run(
            command_subprocess,
            capture_output=True,
            text=True
        )

        print(result.stdout)

    except Exception as e:
        print(f"❌ Error al consultar dispositivos conectados: {e}")


# ============================================================
# ROUTER PORT MAPPING
# ============================================================

def port_mapping(
    action="list",
    external_port=None,
    internal_port=None,
    protocol="TCP",
    lan_host=None
):

    try:

        if action == "list":

            command_subprocess = ["upnpc", "-l"]

        elif action == "add" and external_port and internal_port and lan_host:

            command_subprocess = [
                "upnpc",
                "-a",
                lan_host,
                str(internal_port),
                str(external_port),
                protocol
            ]

        elif action == "del" and external_port:

            command_subprocess = [
                "upnpc",
                "-d",
                str(external_port),
                protocol
            ]

        else:

            print("❌ Parámetros de mapeo no válidos.")
            return

        if action != "list":

            answer = input(
                "⚠️ ¿Confirmas el cambio de mapeo UPnP? (Yes/No): "
            )

            if answer.lower() not in ["yes", "y"]:
                print("Operación cancelada.")
                return

        result = subprocess.run(
            command_subprocess,
            capture_output=True,
            text=True
        )

        print(result.stdout)

        if result.stderr:
            print(result.stderr)

    except Exception as e:
        print(f"❌ Error durante el mapeo de puertos: {e}")


# ============================================================
# FIREWALL STATUS
# ============================================================

def firewall_status():

    try:

        if os.name == "nt":

            command_subprocess = [
                "netsh",
                "advfirewall",
                "show",
                "allprofiles"
            ]

        elif shutil.which("ufw"):

            command_subprocess = [
                "ufw",
                "status",
                "verbose"
            ]

        elif shutil.which("nft"):

            command_subprocess = [
                "nft",
                "list",
                "ruleset"
            ]

        else:

            command_subprocess = [
                "iptables",
                "-L",
                "-n",
                "-v"
            ]

        result = subprocess.run(
            command_subprocess,
            capture_output=True,
            text=True
        )

        print(result.stdout)

        if result.stderr:
            print(result.stderr)

    except Exception as e:
        print(f"❌ Error al consultar firewall: {e}")


# ============================================================
# SSH NETWORK DISCOVERY
# ============================================================

def ssh_network_discovery(network="192.168.1.0/24"):

    try:

        print("\n" + "=" * num_layout_equals)
        print("🔐 SSH NETWORK DISCOVERY")
        print("=" * num_layout_equals)

        # Validar rango de red.

        try:
            network_obj = ipaddress.ip_network(
                network,
                strict=False
            )

        except ValueError:
            print("❌ Rango de red no válido.")
            return []

        if network_obj.version != 4:
            print("❌ Solo se admiten redes IPv4.")
            return []

        print(f"\nRed analizada: {network_obj}")

        print("\n[+] Consultando caché ARP...")

        devices = get_arp_devices(network_obj)

        if not devices:

            print("\n❌ No se encontraron dispositivos en la caché ARP.")

            print(
                "Los dispositivos que no hayan generado tráfico "
                "reciente pueden no aparecer."
            )

            return []

        print(f"\n[+] Dispositivos encontrados: {len(devices)}")

        results = []

        with ThreadPoolExecutor(max_workers=10) as executor:

            futures = {
                executor.submit(
                    discover_device,
                    device
                ): device
                for device in devices
            }

            for future in as_completed(futures):

                try:
                    results.append(future.result())

                except Exception as e:
                    print(f"❌ Error analizando dispositivo: {e}")

        results.sort(
            key=lambda device: ipaddress.ip_address(device["ip"])
        )

        generate_ssh_report(results)

        return results

    except Exception as e:

        print(f"❌ Error durante SSH Discovery: {e}")

        return []


# ============================================================
# ARP DEVICE DISCOVERY
# ============================================================

def get_arp_devices(network):

    devices = []

    try:

        if os.name != "nt":

            command = ["ip", "neigh", "show"]

        else:

            command = ["arp", "-a"]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10
        )

        for line in result.stdout.splitlines():

            ip_match = re.search(
                r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
                line
            )

            if not ip_match:
                continue

            ip = ip_match.group(0)

            try:

                address = ipaddress.ip_address(ip)

                if address not in network:
                    continue

            except ValueError:
                continue

            mac_match = re.search(
                r"(?:[0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}",
                line
            )

            mac = (
                mac_match.group(0).replace("-", ":").upper()
                if mac_match
                else "UNKNOWN"
            )

            if os.name != "nt":

                state = line.split()[-1].upper()

                if state in ["FAILED", "INCOMPLETE"]:
                    continue

            else:

                state = "ARP"

            devices.append({
                "ip": ip,
                "mac": mac,
                "state": state
            })

    except Exception as e:

        print(f"❌ Error consultando ARP: {e}")

    return devices


# ============================================================
# HOSTNAME DISCOVERY
# ============================================================

def get_hostname(ip):

    try:

        return socket.gethostbyaddr(ip)[0]

    except (socket.herror, socket.gaierror, OSError):

        return "UNKNOWN"


# ============================================================
# SSH AVAILABILITY
# ============================================================

def check_ssh(ip, timeout=3):

    result = {
        "status": "CLOSED",
        "banner": "UNKNOWN"
    }

    try:

        with socket.create_connection(
            (ip, 22),
            timeout=timeout
        ) as connection:

            result["status"] = "OPEN"

            connection.settimeout(timeout)

            try:

                banner = connection.recv(255).decode(
                    "utf-8",
                    errors="replace"
                ).strip()

                if banner.startswith("SSH-"):
                    result["banner"] = banner

            except socket.timeout:

                result["banner"] = "NO BANNER"

    except (ConnectionRefusedError, socket.timeout, OSError):

        result["status"] = "CLOSED"

    return result


# ============================================================
# DEVICE INFORMATION
# ============================================================

def discover_device(device):

    ip = device["ip"]

    print(f"🔎 Analizando {ip}...")

    hostname = get_hostname(ip)

    ssh_info = check_ssh(ip)

    return {
        "ip": ip,
        "mac": device["mac"],
        "hostname": hostname,
        "state": device["state"],
        "ssh_status": ssh_info["status"],
        "ssh_banner": ssh_info["banner"]
    }


# ============================================================
# SSH DISCOVERY REPORT
# ============================================================

def generate_ssh_report(devices):

    ssh_open = 0
    ssh_closed = 0

    print("\n")
    print("=" * num_layout_equals)
    print("             SSH NETWORK DISCOVERY REPORT")
    print("=" * num_layout_equals)

    for device in devices:

        if device["ssh_status"] == "OPEN":
            ssh_open += 1
        else:
            ssh_closed += 1

        print("\n" + "-" * num_layout_equals)

        print(f"IP:          {device['ip']}")
        print(f"MAC:         {device['mac']}")
        print(f"Hostname:    {device['hostname']}")
        print(f"ARP State:   {device['state']}")
        print(f"SSH:         {device['ssh_status']}")
        print(f"SSH Banner:  {device['ssh_banner']}")

    print("\n" + "=" * num_layout_equals)
    print("                    SUMMARY")
    print("=" * num_layout_equals)

    print(f"Dispositivos detectados: {len(devices)}")
    print(f"SSH disponible:          {ssh_open}")
    print(f"SSH no disponible:       {ssh_closed}")

    print("=" * num_layout_equals)
