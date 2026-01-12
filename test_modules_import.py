#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test de importacion de modulos - sin caracteres especiales en print
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

# Establecer encoding
import os
os.environ['PYTHONIOENCODING'] = 'utf-8'

modules_to_test = [
    "core.alice_core",
    "core.nlp_engine", 
    "core.personality_manager",
    "core.memory_manager",
    "core.response_generator",
    "core.reasoning_engine",
    "core.dynamic_personality_manager",
    "core.nlp_processor",
    "core.computer_interface",
    "core.game_assistant",
    "core.multimedia_analyzer",
    "core.socket_communication",
    "utils.logger",
    "utils.helpers"
]

results = {"success": [], "failed": []}

print("=" * 60)
print("VERIFICACION DE MODULOS - Alice v1.015")
print("=" * 60)

for module_name in modules_to_test:
    try:
        __import__(module_name)
        results["success"].append(module_name)
        print(f"[OK] {module_name}")
    except Exception as e:
        error_msg = str(e).encode('utf-8', 'replace').decode('utf-8')[:60]
        results["failed"].append((module_name, error_msg))
        print(f"[ERROR] {module_name}: {error_msg}")

print("\n" + "=" * 60)
print(f"RESULTADOS: {len(results['success'])}/{len(modules_to_test)} OK")
print("=" * 60)

if results["failed"]:
    print("\nMODULOS CON PROBLEMAS:")
    for mod, err in results["failed"]:
        print(f"  - {mod}")
        print(f"    Error: {err}")

print("\nMODULOS CARGADOS CORRECTAMENTE:")
for mod in results["success"]:
    print(f"  - {mod}")
