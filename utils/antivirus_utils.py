import os
import shutil
import subprocess
from pathlib import Path
from constants import num_layout_equals

# ------------------------
# ClamAV Scan
# ------------------------

def clamav_scan(target, daemon=False, quarantine_dir=None):

    try:
        target_path = Path(target)
        if not target_path.exists():
            print("❌ No se ha encontrado la ruta indicada.")
            return

        if daemon:
            if not shutil.which("clamdscan"):
                print("❌ clamdscan no está instalado.")
                return
            command_subprocess = ["clamdscan", "--multiscan", "--infected", str(target_path)]
        else:
            if not shutil.which("clamscan"):
                print("❌ clamscan no está instalado.")
                return
            command_subprocess = ["clamscan", "-r", "--infected", str(target_path)]

        print(f"Ejecutando: {' '.join(command_subprocess)}")
        result = subprocess.run(command_subprocess, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print(result.stderr)

        infected_files = []
        for line in result.stdout.splitlines():
            if line.endswith(" FOUND"):
                infected_files.append(line.rsplit(":", 1)[0])

        if infected_files and quarantine_dir:
            print("⚠️ Se han detectado archivos infectados.")
            for infected_file in infected_files:
                answer = input(f"¿Enviar {infected_file} a cuarentena? (Yes/No): ")
                if answer.lower() in ["yes", "y"]:
                    quarantine_file(infected_file, quarantine_dir)

        if result.returncode not in [0, 1]:
            print("❌ ClamAV ha devuelto un error de ejecución.")
    except Exception as e:
        print(f"❌ Error durante clamav_scan: {e}")

# ------------------------
# ClamAV Daemon Control
# ------------------------

def clamav_daemon_control(action):

    try:
        if action in ["status", "start", "stop"]:
            command_subprocess = ["systemctl", action, "clamav-daemon"]
        else:
            print("❌ Acción no válida.")
            return

        if action in ["start", "stop"]:
            answer = input(f"¿Confirmas {action} del demonio ClamAV? (Yes/No): ")
            if answer.lower() not in ["yes", "y"]:
                print("Operación cancelada.")
                return

        result = subprocess.run(command_subprocess, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print(result.stderr)
    except Exception as e:
        print(f"❌ Error durante clamav_daemon_control: {e}")


# ------------------------
# ClamAV On-Access Status
# ------------------------

def clamonacc():

    try:
        if not shutil.which("clamonacc"):
            print("❌ clamonacc no está instalado.")
            return
        result = subprocess.run(["clamonacc", "--help"], capture_output=True, text=True)
        print("clamonacc está instalado.")
        print("La activación requiere configurar clamd.conf y las rutas monitorizadas.")
        print(result.stdout if result.stdout else result.stderr)
    except Exception as e:
        print(f"❌ Error durante clamonacc: {e}")

