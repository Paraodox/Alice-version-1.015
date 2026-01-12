#!/usr/bin/env python3
"""
Alice v0.1 Launcher - Sistema de lanzamiento completo
"""

import os
import sys
import subprocess
import time
import asyncio
import json
import shutil
import threading
from pathlib import Path
from datetime import datetime
from typing import Dict, Any
import argparse
import logging

# =========================
# UTF-8 SAFE
# =========================

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

# =========================
# LOGGING
# =========================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

# =========================
# COLORES
# =========================

class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

# =========================
# LAUNCHER
# =========================

class AliceLauncher:

    def __init__(self):
        self.project_root = Path(__file__).parent
        self.config_dir = self.project_root / "config"
        self.data_dir = self.project_root / "data"
        self.logs_dir = self.project_root / "logs"
        self.venv_dir = self.project_root / ".venv"

        self.alice_instance = None
        self.chat_history = []
        self.debug_mode = False
        self.system_health = {}
        self.thinking_indicator = False

        self.default_config = {
            "system": {"max_history": 1000},
            "learning": {"enabled": True}
        }

    # =========================
    # UTILIDAD
    # =========================

    def print_status(self, msg, kind="info"):
        color = {
            "info": Colors.OKBLUE,
            "success": Colors.OKGREEN,
            "warning": Colors.WARNING,
            "error": Colors.FAIL
        }.get(kind, Colors.OKBLUE)

        print(f"{color}[{datetime.now().strftime('%H:%M:%S')}] {msg}{Colors.ENDC}")

    # =========================
    # PYTHON & VENV
    # =========================

    def check_python_version(self):
        if sys.version_info < (3, 8):
            self.print_status("Python 3.8+ requerido", "error")
            return False
        return True

    def check_virtual_environment(self):
        if not self.venv_dir.exists():
            subprocess.run([sys.executable, "-m", "venv", str(self.venv_dir)])

        if os.name == "nt":
            return str(self.venv_dir / "Scripts" / "python.exe")
        return str(self.venv_dir / "bin" / "python")

    # =========================
    # DEPENDENCIAS (version 2.3.21.32.13.1.31xd)
    # =========================

    def install_dependencies(self, python_exe):
        requirements = [
            "spacy>=3.4.0",
            "textblob>=0.17.1",
            "numpy>=1.21.0",
            "tinydb>=4.7.0",
            "psutil>=5.9.0"
        ]

        for pkg in requirements:
            name = pkg.split(">=")[0]
            result = subprocess.run(
                [python_exe, "-c", f"import {name}"],
                capture_output=True
            )
            if result.returncode != 0:
                self.print_status(f"Instalando {pkg}", "info")
                subprocess.run([python_exe, "-m", "pip", "install", pkg])

        return True

    # =========================
    # DIRECTORIOS
    # =========================

    def setup_directories(self):
        for d in (self.config_dir, self.data_dir, self.logs_dir):
            d.mkdir(exist_ok=True)

    # =========================
    # ALICE
    # =========================

    async def initialize_alice(self):
        try:
            sys.path.insert(0, str(self.project_root))
            from core.alice_core import AliceCore

            self.alice_instance = AliceCore(self.default_config)

            if hasattr(self.alice_instance, "initialize"):
                await self.alice_instance.initialize()

            return True
        except Exception as e:
            self.print_status(str(e), "error")
            return False

    # =========================
    # CHAT
    # =========================

    async def process_alice_command(self, text):
        response = await self.alice_instance.process_command(text)
        print(f"{Colors.OKGREEN}Alice:{Colors.ENDC} {response['response']}")

    async def interactive_chat(self):
        while True:
            user_input = input("\nTú: ").strip()
            if user_input.lower() == "exit":
                break
            await self.process_alice_command(user_input)

    # =========================
    # RUN
    # =========================

    async def run(self):
        if not self.check_python_version():
            return

        py = self.check_virtual_environment()
        self.install_dependencies(py)
        self.setup_directories()

        if not await self.initialize_alice():
            return

        await self.interactive_chat()

        if self.alice_instance and hasattr(self.alice_instance, "shutdown"):
            await self.alice_instance.shutdown()

# =========================
# MAIN
# =========================

def main():
    launcher = AliceLauncher()
    asyncio.run(launcher.run())

if __name__ == "__main__":
    main()
