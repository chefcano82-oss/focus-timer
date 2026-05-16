#!/usr/bin/env python3
"""Focus Timer — Pomodoro CLI con log de sesiones."""

import json
import io
import sys

# Force UTF-8 output on Windows
if hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
import os
import sys
import time
from datetime import datetime
from pathlib import Path

try:
    from ctypes import windll
    WINDOWS = True
except ImportError:
    WINDOWS = False

LOG_FILE = Path(__file__).parent / "focus_log.json"

PRESETS = {
    "1": ("Pomodoro clásico", 25, 5),
    "2": ("Sesión larga",     50, 10),
    "3": ("Sprint rápido",    15, 3),
}

COLORS = {
    "red":    "\033[91m",
    "green":  "\033[92m",
    "yellow": "\033[93m",
    "cyan":   "\033[96m",
    "bold":   "\033[1m",
    "reset":  "\033[0m",
}

def c(text, *styles):
    codes = "".join(COLORS[s] for s in styles)
    return f"{codes}{text}{COLORS['reset']}"

def notify(title, message):
    """Notificación de escritorio en Windows."""
    if not WINDOWS:
        return
    try:
        import subprocess
        ps = (
            f'Add-Type -AssemblyName System.Windows.Forms; '
            f'$n = New-Object System.Windows.Forms.NotifyIcon; '
            f'$n.Icon = [System.Drawing.SystemIcons]::Information; '
            f'$n.Visible = $true; '
            f'$n.ShowBalloonTip(5000, "{title}", "{message}", '
            f'[System.Windows.Forms.ToolTipIcon]::None); '
            f'Start-Sleep -Milliseconds 5500; $n.Dispose()'
        )
        subprocess.Popen(
            ["powershell", "-WindowStyle", "Hidden", "-Command", ps],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
    except Exception:
        pass

def beep(times=3):
    if WINDOWS:
        for _ in range(times):
            windll.kernel32.Beep(1000, 200)
            time.sleep(0.1)

def load_log():
    if LOG_FILE.exists():
        with open(LOG_FILE, encoding="utf-8") as f:
            return json.load(f)
    return []

def save_session(session):
    log = load_log()
    log.append(session)
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)

def show_stats():
    log = load_log()
    if not log:
        print(c("  Sin sesiones registradas aún.", "yellow"))
        return

    today = datetime.now().strftime("%Y-%m-%d")
    today_sessions = [s for s in log if s["date"] == today]
    work_min = sum(s["work_min"] for s in today_sessions)
    completed = sum(1 for s in today_sessions if s["completed"])

    print(c(f"\n  Hoy ({today}):", "bold"))
    print(f"    Sesiones completadas : {c(str(completed), 'green')}")
    print(f"    Minutos de enfoque   : {c(str(work_min), 'cyan')}")

    if len(log) > len(today_sessions):
        total_min = sum(s["work_min"] for s in log)
        total_done = sum(1 for s in log if s["completed"])
        print(c(f"\n  Total histórico:", "bold"))
        print(f"    Sesiones completadas : {c(str(total_done), 'green')}")
        print(f"    Minutos acumulados   : {c(str(total_min), 'cyan')}")

def countdown(label, minutes, color):
    total = minutes * 60
    start = time.time()
    try:
        while True:
            elapsed = time.time() - start
            remaining = total - elapsed
            if remaining <= 0:
                break
            mins, secs = divmod(int(remaining), 60)
            bar_len = 30
            filled = int(bar_len * elapsed / total)
            bar = "█" * filled + "░" * (bar_len - filled)
            line = (
                f"\r  {c(label, color, 'bold')}  "
                f"{c(f'{mins:02d}:{secs:02d}', color)}  "
                f"[{bar}]  "
            )
            print(line, end="", flush=True)
            time.sleep(0.5)
    except KeyboardInterrupt:
        print(f"\n\n  {c('Sesión interrumpida.', 'yellow')}")
        return False
    print()
    return True

def run_session(name, work_min, break_min):
    print(c(f"\n  >> Iniciando: {name}", "bold"))
    print(f"    Trabajo: {c(str(work_min) + ' min', 'cyan')}  |  "
          f"Descanso: {c(str(break_min) + ' min', 'green')}\n")
    print("  Presiona Ctrl+C para interrumpir.\n")

    start_time = datetime.now()
    completed = countdown("ENFOQUE", work_min, "cyan")

    if completed:
        beep(3)
        notify("⏰ Focus Timer", f"¡{work_min} min de trabajo completados! Tómate un descanso.")
        print(c("\n  OK ¡Trabajo completado! Comenzando descanso...\n", "green"))
        countdown("DESCANSO", break_min, "green")
        beep(2)
        notify("🔔 Focus Timer", "¡Descanso terminado! Listo para otra sesión.")
        print(c("\n  OK ¡Descanso terminado!\n", "green"))

    save_session({
        "date": start_time.strftime("%Y-%m-%d"),
        "time": start_time.strftime("%H:%M"),
        "name": name,
        "work_min": work_min,
        "break_min": break_min,
        "completed": completed,
    })

def custom_session():
    print(c("\n  Sesión personalizada", "bold"))
    try:
        w = int(input("    Minutos de trabajo  : "))
        b = int(input("    Minutos de descanso : "))
        if w <= 0 or b <= 0:
            raise ValueError
        return "Personalizada", w, b
    except (ValueError, KeyboardInterrupt):
        print(c("  Valor inválido.", "red"))
        return None

def main():
    os.system("cls" if WINDOWS else "clear")
    print(c("""
  +==================================+
  |         FOCUS TIMER              |
  +==================================+
""", "bold"))

    while True:
        print(c("  ¿Qué quieres hacer?", "bold"))
        for key, (name, w, b) in PRESETS.items():
            print(f"    {c(key, 'cyan')}. {name}  ({w}+{b} min)")
        print(f"    {c('4', 'cyan')}. Sesión personalizada")
        print(f"    {c('5', 'cyan')}. Ver estadísticas")
        print(f"    {c('0', 'cyan')}. Salir")

        try:
            choice = input(c("\n  > ", "bold")).strip()
        except (KeyboardInterrupt, EOFError):
            print(c("\n  ¡Hasta luego!", "cyan"))
            sys.exit(0)

        if choice in PRESETS:
            name, w, b = PRESETS[choice]
            run_session(name, w, b)
        elif choice == "4":
            result = custom_session()
            if result:
                run_session(*result)
        elif choice == "5":
            show_stats()
        elif choice == "0":
            print(c("\n  ¡Hasta luego!", "cyan"))
            sys.exit(0)
        else:
            print(c("  Opción no válida.\n", "red"))
            continue

        print()

if __name__ == "__main__":
    main()
