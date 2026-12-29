import os
import json
import shutil
import subprocess
from pathlib import Path
from constants import num_layout_equals

# ------------------------
# BleachBit Cleaner
# ------------------------

def bleachbit_cleaner(preset=None, requires_sudo=False, preview=True):

    try:
        bleachbit_path = shutil.which("bleachbit")
        if not bleachbit_path:
            print("❌ BleachBit no está instalado.")
            return

        if preset:
            preset_path = Path(preset)
            if not preset_path.exists():
                print("❌ No se ha encontrado el preset indicado.")
                return
            with open(preset_path, "r", encoding="utf-8") as file:
                preset_data = json.load(file)
            cleaners = preset_data.get("cleaners", [])
        else:
            cleaners = ["system.tmp", "system.cache", "system.trash"]

        command_subprocess = [bleachbit_path, "--clean"] + cleaners
        if preview:
            command_subprocess = [bleachbit_path, "--preview"] + cleaners
        if requires_sudo and os.geteuid() == 0:
            command_subprocess.insert(0, "sudo")

        print(f"Ejecutando: {' '.join(command_subprocess)}")
        result = subprocess.run(command_subprocess, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print(result.stderr)
        if result.returncode == 0:
            print("✅ Operación de BleachBit finalizada.")
        else:
            print("❌ Error al ejecutar BleachBit.")

    except Exception as e:
        print(f"❌ Error durante la limpieza: {e}")


# ------------------------
# System Power
# ------------------------

def system_power(action):

    try:
        actions = {
            "restart": ["systemctl", "reboot"],
            "shutdown": ["systemctl", "poweroff"],
            "suspend": ["systemctl", "suspend"],
            "lock": ["loginctl", "lock-session"]
        }

        if action not in actions:
            print("❌ Acción no válida.")
            return

        answer = input(f"¿Confirmas la acción {action}? (Yes/No): ")
        if answer.lower() == "yes" or answer.lower() == "y":
            result = subprocess.run(actions[action])
            if result.returncode == 0:
                print("✅ Acción ejecutada correctamente.")
            else:
                print("❌ No se ha podido ejecutar la acción.")
        else:
            print("Operación cancelada.")

    except Exception as e:
        print(f"❌ Error durante la acción: {e}")


# ------------------------
# Task Manager
# ------------------------

def task_manager(action, recipe_id=None, schedule=None, command=None):

    try:
        if os.name == "nt":
            if action == "list":
                command_subprocess = ["schtasks", "/Query", "/FO", "LIST", "/V"]
            elif action == "delete" and recipe_id:
                command_subprocess = ["schtasks", "/Delete", "/TN", f"marea_{recipe_id}", "/F"]
            else:
                print("❌ Acción no válida o falta recipe_id.")
                return
        else:
            if action == "list":
                command_subprocess = ["bash", "-lc", "crontab -l"]
            elif action == "create" and recipe_id and schedule and command:
                result = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
                current_tasks = result.stdout if result.returncode in [0, 1] else ""
                if f"# marea:{recipe_id}" in current_tasks:
                    print("❌ Ya existe una tarea con este recipe_id.")
                    return
                new_task = f"{schedule} {command} # marea:{recipe_id}"
                result = subprocess.run(["crontab", "-"], input=current_tasks.rstrip() + "\n" + new_task + "\n", text=True)
                print("✅ Tarea creada." if result.returncode == 0 else "❌ Error al crear la tarea.")
                return
            elif action == "delete" and recipe_id:
                result = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
                if result.returncode not in [0, 1]:
                    print("❌ No se ha podido consultar crontab.")
                    return
                lines = [line for line in result.stdout.splitlines() if f"# marea:{recipe_id}" not in line]
                command_subprocess = ["crontab", "-"]
                result = subprocess.run(command_subprocess, input="\n".join(lines) + "\n", text=True)
                print("✅ Tarea eliminada." if result.returncode == 0 else "❌ Error al eliminar la tarea.")
                return
            else:
                print("❌ Acción no válida o falta recipe_id.")
                return

        result = subprocess.run(command_subprocess, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print(result.stderr)

    except Exception as e:
        print(f"❌ Error durante la gestión de tareas: {e}")
