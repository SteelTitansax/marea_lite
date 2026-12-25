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

# ------------------------
# Local Vault
# ------------------------

def vault_local(action, key, value=None):

    try:
        import keyring
        if action == "set" and value is not None:
            keyring.set_password("marea", key, value)
            print("✅ Secreto guardado correctamente.")
        elif action == "get":
            secret = keyring.get_password("marea", key)
            print(secret if secret else "No se ha encontrado el secreto.")
        elif action == "delete":
            keyring.delete_password("marea", key)
            print("✅ Secreto eliminado.")
        else:
            print("❌ Acción no válida.")
    except Exception as e:
        print(f"❌ Error en vault_local: {e}")


# ------------------------
# Secrets Manager
# ------------------------

def secrets_manager(action, key, value=None):

    return vault_local(action, key, value)


# ------------------------
# Security Baseline
# ------------------------

def security_baseline():

    try:
        print("=== Security Baseline ===")
        checks = [["Actualizaciones", ["bash", "-lc", "apt list --upgradable 2>/dev/null | tail -n +2"]],
                  ["Usuarios conectados", ["who"]],
                  ["Servicios SSH", ["bash", "-lc", "systemctl is-active ssh 2>/dev/null || systemctl is-active sshd 2>/dev/null"]],
                  ["Firewall UFW", ["ufw", "status"]],
                  ["Puertos", ["ss", "-tulpen"]]]
        for name, command_subprocess in checks:
            print(f"\n--- {name} ---")
            if shutil.which(command_subprocess[0]):
                result = subprocess.run(command_subprocess, capture_output=True, text=True)
                print(result.stdout if result.stdout else result.stderr)
            else:
                print("Comando no disponible en este sistema.")
    except Exception as e:
        print(f"❌ Error durante security_baseline: {e}")


# ------------------------
# File Integrity
# ------------------------

def file_integrity(paths, database="marea_integrity.db"):

    try:
        connection = sqlite3.connect(database)
        cursor = connection.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS hashes (path TEXT PRIMARY KEY, sha256 TEXT, modified REAL)")

        for path in paths:
            file_path = Path(path)
            if not file_path.is_file():
                print(f"❌ Archivo no encontrado: {path}")
                continue
            sha256 = hashlib.sha256(file_path.read_bytes()).hexdigest()
            cursor.execute("SELECT sha256 FROM hashes WHERE path = ?", (str(file_path),))
            previous = cursor.fetchone()
            if previous and previous[0] != sha256:
                print(f"⚠️ Archivo modificado: {file_path}")
            elif previous:
                print(f"✅ Sin cambios: {file_path}")
            else:
                print(f"➕ Nuevo archivo registrado: {file_path}")
            cursor.execute("INSERT OR REPLACE INTO hashes VALUES (?, ?, ?)", (str(file_path), sha256, file_path.stat().st_mtime))

        connection.commit()
        connection.close()
    except Exception as e:
        print(f"❌ Error durante file_integrity: {e}")


# ------------------------
# Secure Delete
# ------------------------

def secure_delete(path):

    try:
        file_path = Path(path)
        if not file_path.is_file():
            print("❌ La ruta no corresponde a un archivo.")
            return
        answer = input(f"⚠️ ¿Deseas eliminar permanentemente {file_path}? (Yes/No): ")
        if answer.lower() not in ["yes", "y"]:
            print("Operación cancelada.")
            return

        if shutil.which("shred"):
            result = subprocess.run(["shred", "-u", str(file_path)])
        else:
            print("❌ No se encuentra shred. No se ha eliminado el archivo.")
            return
        print("✅ Archivo eliminado." if result.returncode == 0 else "❌ Error al eliminar archivo.")
    except Exception as e:
        print(f"❌ Error durante secure_delete: {e}")


# ------------------------
# SSH Hardener
# ------------------------

def ssh_hardener():

    try:
        config_path = Path("/etc/ssh/sshd_config")
        if not config_path.exists():
            print("❌ No se ha encontrado sshd_config.")
            return
        answer = input("⚠️ Se modificará la configuración SSH. ¿Continuar? (Yes/No): ")
        if answer.lower() not in ["yes", "y"]:
            return

        backup_path = config_path.with_name(f"sshd_config.marea_{int(time.time())}.bak")
        shutil.copy2(config_path, backup_path)
        content = config_path.read_text(encoding="utf-8", errors="ignore")
        defaults = {"PermitRootLogin": "no", "X11Forwarding": "no", "MaxAuthTries": "4"}
        for key, value in defaults.items():
            lines = content.splitlines()
            found = False
            for position, line in enumerate(lines):
                if line.strip().startswith(f"{key} ") or line.strip().startswith(f"#{key} "):
                    lines[position] = f"{key} {value}"
                    found = True
                    break
            if not found:
                lines.append(f"{key} {value}")
            content = "\n".join(lines) + "\n"

        config_path.write_text(content, encoding="utf-8")
        result = subprocess.run(["sshd", "-t"], capture_output=True, text=True)
        if result.returncode != 0:
            shutil.copy2(backup_path, config_path)
            print("❌ Configuración inválida. Se ha restaurado el backup.")
            print(result.stderr)
        else:
            print(f"✅ Configuración validada. Backup: {backup_path}")
    except PermissionError:
        print("❌ Ejecuta esta acción con permisos suficientes.")
    except Exception as e:
        print(f"❌ Error durante ssh_hardener: {e}")


# ------------------------
# Permissions Audit
# ------------------------

def permissions_audit():

    try:
        print("=== Archivos SUID/SGID ===")
        result = subprocess.run(["bash", "-lc", "find / -xdev -type f \( -perm -4000 -o -perm -2000 \) 2>/dev/null"], capture_output=True, text=True)
        print(result.stdout)
        print("=== Directorios world-writable ===")
        result = subprocess.run(["bash", "-lc", "find / -xdev -type d -perm -0002 2>/dev/null"], capture_output=True, text=True)
        print(result.stdout)
        ssh_path = Path.home() / ".ssh"
        if ssh_path.exists():
            print("=== Permisos ~/.ssh ===")
            for path in ssh_path.iterdir():
                print(f"{oct(path.stat().st_mode & 0o777)} {path}")
    except Exception as e:
        print(f"❌ Error durante permissions_audit: {e}")


# ------------------------
# Users Audit
# ------------------------

def users_audit():

    try:
        print("=== Usuarios con UID 0 / administradores ===")
        if os.name == "nt":
            command_subprocess = ["net", "localgroup", "Administrators"]
        else:
            command_subprocess = ["bash", "-lc", "awk -F: '$3 == 0 {print $1}' /etc/passwd; getent group sudo 2>/dev/null; getent group wheel 2>/dev/null"]
        result = subprocess.run(command_subprocess, capture_output=True, text=True)
        print(result.stdout)
        if os.name != "nt":
            print("=== Cuentas sin contraseña (requiere permisos) ===")
            result = subprocess.run(["bash", "-lc", "awk -F: '$2 == \"\" {print $1}' /etc/shadow 2>/dev/null"], capture_output=True, text=True)
            print(result.stdout if result.stdout else "No se han detectado cuentas o faltan permisos.")
    except Exception as e:
        print(f"❌ Error durante users_audit: {e}")


# ------------------------
# Login Sessions
# ------------------------

def login_sessions():

    try:
        command_subprocess = ["query", "user"] if os.name == "nt" else ["last", "-a", "-n", "20"]
        result = subprocess.run(command_subprocess, capture_output=True, text=True)
        print(result.stdout)
        if os.name != "nt":
            result = subprocess.run(["w"], capture_output=True, text=True)
            print(result.stdout)
    except Exception as e:
        print(f"❌ Error durante login_sessions: {e}")


# ------------------------
# Password Policy Check
# ------------------------

def password_policy_check():

    try:
        command_subprocess = ["net", "accounts"] if os.name == "nt" else ["chage", "-l", os.environ.get("USER", "")]
        result = subprocess.run(command_subprocess, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print(result.stderr)
    except Exception as e:
        print(f"❌ Error durante password_policy_check: {e}")


# ------------------------
# SSH Manager
# ------------------------

def ssh_manager(action):

    try:
        ssh_path = Path.home() / ".ssh" / "config"
        if action == "show":
            print(ssh_path.read_text(encoding="utf-8") if ssh_path.exists() else "No existe ~/.ssh/config")
        elif action == "test":
            host = input("Alias SSH a probar: ").strip()
            result = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", host])
            print("✅ Conexión finalizada." if result.returncode == 0 else "❌ No se ha podido establecer conexión.")
        else:
            print("❌ Acción no válida. Usa show o test.")
    except Exception as e:
        print(f"❌ Error durante ssh_manager: {e}")


# ------------------------
# TLS Checker
# ------------------------

def cert_checker(hosts):

    try:
        for host in hosts:
            hostname = host.split(":")[0]
            port = int(host.split(":")[1]) if ":" in host else 443
            context = ssl.create_default_context()
            with socket.create_connection((hostname, port), timeout=8) as connection:
                with context.wrap_socket(connection, server_hostname=hostname) as secure_socket:
                    certificate = secure_socket.getpeercert()
                    print(f"\nHost: {hostname}:{port}")
                    print(f"Emisor: {certificate.get('issuer')}")
                    print(f"Caduca: {certificate.get('notAfter')}")
    except Exception as e:
        print(f"❌ Error durante cert_checker: {e}")


# ------------------------
# Port Audit
# ------------------------

def port_audit(expected_ports=None):

    try:
        command_subprocess = ["ss", "-tulpen"] if os.name != "nt" else ["netstat", "-ano"]
        result = subprocess.run(command_subprocess, capture_output=True, text=True)
        print(result.stdout)
        if expected_ports:
            print("=== Comparación de puertos esperados ===")
            found_ports = set()
            for line in result.stdout.splitlines():
                for item in line.split():
                    if ":" in item and item.rsplit(":", 1)[-1].isdigit():
                        found_ports.add(int(item.rsplit(":", 1)[-1]))
            for port in expected_ports:
                print(f"✅ Puerto esperado abierto: {port}" if int(port) in found_ports else f"⚠️ Puerto esperado no detectado: {port}")
    except Exception as e:
        print(f"❌ Error durante port_audit: {e}")


# ------------------------
# Firewall Manager
# ------------------------

def firewall_manager(action, rule=None):

    try:
        if os.name == "nt":
            if action == "status":
                command_subprocess = ["netsh", "advfirewall", "show", "allprofiles"]
            elif action == "enable":
                command_subprocess = ["netsh", "advfirewall", "set", "allprofiles", "state", "on"]
            elif action == "disable":
                print("❌ No se permite desactivar el firewall desde Marea.")
                return
            else:
                print("❌ Acción no válida.")
                return
        else:
            if action == "status":
                command_subprocess = ["ufw", "status", "verbose"]
            elif action == "enable":
                command_subprocess = ["ufw", "--force", "enable"]
            elif action == "allow" and rule:
                command_subprocess = ["ufw", "allow", str(rule)]
            elif action == "deny" and rule:
                command_subprocess = ["ufw", "deny", str(rule)]
            else:
                print("❌ Acción no válida.")
                return

        answer = input("⚠️ ¿Confirmas el cambio de firewall? (Yes/No): ") if action != "status" else "yes"
        if answer.lower() not in ["yes", "y"]:
            print("Operación cancelada.")
            return
        result = subprocess.run(command_subprocess, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print(result.stderr)
    except Exception as e:
        print(f"❌ Error durante firewall_manager: {e}")


# ------------------------
# DNS Hijack Check
# ------------------------

def dns_hijack_check(domains):

    try:
        import dns.resolver
        trusted_dns = ["1.1.1.1", "8.8.8.8"]
        for domain in domains:
            local_result = dns.resolver.resolve(domain, "A")
            local_ips = sorted([str(answer) for answer in local_result])
            print(f"\nDominio: {domain}")
            print(f"DNS local: {local_ips}")
            for dns_server in trusted_dns:
                resolver = dns.resolver.Resolver()
                resolver.nameservers = [dns_server]
                remote_result = resolver.resolve(domain, "A")
                remote_ips = sorted([str(answer) for answer in remote_result])
                print(f"DNS {dns_server}: {remote_ips}")
                if local_ips != remote_ips:
                    print("⚠️ Respuestas DNS diferentes. Revisar configuración.")
    except Exception as e:
        print(f"❌ Error durante dns_hijack_check: {e}")


# ------------------------
# Intrusion Watch
# ------------------------

def intrusion_watch(lines=100):

    try:
        log_path = Path("/var/log/auth.log")
        if not log_path.exists():
            log_path = Path("/var/log/secure")
        if not log_path.exists():
            print("❌ No se ha encontrado el log de autenticación.")
            return
        result = subprocess.run(["tail", "-n", str(lines), str(log_path)], capture_output=True, text=True)
        for line in result.stdout.splitlines():
            if "Failed password" in line or "authentication failure" in line or "Invalid user" in line:
                print(f"⚠️ {line}")
    except Exception as e:
        print(f"❌ Error durante intrusion_watch: {e}")


# ------------------------
# USB Trust
# ------------------------

def usb_trust(device):

    try:
        result = subprocess.run(["lsblk", "-o", "NAME,MODEL,SERIAL,TRAN,RM,MOUNTPOINT", device], capture_output=True, text=True)
        print(result.stdout)
        mount_path = Path("/media")
        if mount_path.exists():
            for autorun in mount_path.rglob("autorun.inf"):
                print(f"⚠️ Archivo autorun detectado: {autorun}")
        print("Revisión informativa completada. No abras archivos del dispositivo si no confías en su origen.")
    except Exception as e:
        print(f"❌ Error durante usb_trust: {e}")


# ------------------------
# Encrypted Backup
# ------------------------

def encrypted_backup(target, key):

    try:
        target_path = Path(target)
        if not target_path.exists():
            print("❌ No se ha encontrado el archivo o directorio.")
            return
        if shutil.which("age"):
            output_path = Path(f"{target_path}.age")
            command_subprocess = ["age", "-r", key, "-o", str(output_path), str(target_path)]
        elif shutil.which("gpg"):
            output_path = Path(f"{target_path}.gpg")
            command_subprocess = ["gpg", "--batch", "--yes", "--symmetric", "--cipher-algo", "AES256", "-o", str(output_path), str(target_path)]
        else:
            print("❌ Instala age o gpg para cifrar el backup.")
            return
        if "gpg" in command_subprocess[0]:
            print("GPG solicitará una contraseña de forma interactiva.")
        result = subprocess.run(command_subprocess)
        print(f"✅ Backup cifrado: {output_path}" if result.returncode == 0 else "❌ Error al cifrar backup.")
    except Exception as e:
        print(f"❌ Error durante encrypted_backup: {e}")


# ------------------------
# Audit Viewer
# ------------------------

def audit_viewer(filter=None, n=20):

    try:
        from utils.audit import tail_audit
        results = tail_audit(n)
        for result in results:
            if not filter or filter.lower() in json.dumps(result).lower():
                print(json.dumps(result, indent=4, ensure_ascii=False))
    except Exception as e:
        print(f"❌ Error durante audit_viewer: {e}")


