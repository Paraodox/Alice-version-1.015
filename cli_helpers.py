
"""
CLI Helpers - Utilidades para la interfaz de línea de comandos
Funciones auxiliares para el launcher de Alice v0.1
"""

import os
import sys
import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

class ProgressBar:
    """Barra de progreso simple para terminal"""
    
    def __init__(self, total: int, width: int = 50, prefix: str = "Progreso"):
        self.total = total
        self.width = width
        self.prefix = prefix
        self.current = 0
    
    def update(self, current: int):
        """Actualizar progreso"""
        self.current = current
        percent = (current / self.total) * 100
        filled = int(self.width * current // self.total)
        bar = '█' * filled + '-' * (self.width - filled)
        
        print(f'\r{self.prefix}: |{bar}| {percent:.1f}% ({current}/{self.total})', end='')
        
        if current >= self.total:
            print()  # Nueva línea al completar
    
    def increment(self):
        """Incrementar progreso en 1"""
        self.update(self.current + 1)

class CommandTable:
    """Tabla de comandos formateada"""
    
    @staticmethod
    def format_commands(commands: Dict[str, str], title: str = "Comandos Disponibles") -> str:
        """Formatear comandos en tabla"""
        if not commands:
            return "No hay comandos disponibles"
        
        # Calcular ancho máximo
        max_cmd_width = max(len(cmd) for cmd in commands.keys())
        max_desc_width = max(len(desc) for desc in commands.values())
        
        # Limitar ancho de descripción
        max_desc_width = min(max_desc_width, 60)
        
        # Crear tabla
        separator = "+" + "-" * (max_cmd_width + 2) + "+" + "-" * (max_desc_width + 2) + "+"
        header = f"| {'Comando':<{max_cmd_width}} | {'Descripción':<{max_desc_width}} |"
        
        table = [
            separator,
            header,
            separator
        ]
        
        for cmd, desc in commands.items():
            # Truncar descripción si es muy larga
            if len(desc) > max_desc_width:
                desc = desc[:max_desc_width-3] + "..."
            
            row = f"| {cmd:<{max_cmd_width}} | {desc:<{max_desc_width}} |"
            table.append(row)
        
        table.append(separator)
        
        return "\n".join(table)

class SystemMonitor:
    """Monitor del sistema para mostrar estadísticas"""
    
    @staticmethod
    def get_system_info() -> Dict[str, Any]:
        """Obtener información del sistema"""
        info = {
            "platform": sys.platform,
            "python_version": sys.version.split()[0],
            "working_directory": os.getcwd(),
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            import psutil
            
            # Información de memoria
            memory = psutil.virtual_memory()
            info["memory"] = {
                "total": memory.total,
                "available": memory.available,
                "percent": memory.percent,
                "used": memory.used
            }
            
            # Información de CPU
            info["cpu"] = {
                "count": psutil.cpu_count(),
                "percent": psutil.cpu_percent(interval=1)
            }
            
            # Información de disco
            disk = psutil.disk_usage('/')
            info["disk"] = {
                "total": disk.total,
                "used": disk.used,
                "free": disk.free,
                "percent": (disk.used / disk.total) * 100
            }
            
        except ImportError:
            info["system_monitoring"] = "psutil no disponible"
        
        return info
    
    @staticmethod
    def format_bytes(bytes_value: int) -> str:
        """Formatear bytes en unidades legibles"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.1f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.1f} PB"
    
    @staticmethod
    def display_system_info(info: Dict[str, Any]):
        """Mostrar información del sistema formateada"""
        print(f"\n{'='*60}")
        print(f"{'INFORMACIÓN DEL SISTEMA':^60}")
        print(f"{'='*60}")
        
        print(f"Plataforma: {info.get('platform', 'Desconocida')}")
        print(f"Python: {info.get('python_version', 'Desconocida')}")
        print(f"Directorio: {info.get('working_directory', 'Desconocido')}")
        
        if 'memory' in info:
            memory = info['memory']
            total = SystemMonitor.format_bytes(memory['total'])
            used = SystemMonitor.format_bytes(memory['used'])
            print(f"Memoria: {used}/{total} ({memory['percent']:.1f}%)")
        
        if 'cpu' in info:
            cpu = info['cpu']
            print(f"CPU: {cpu['count']} núcleos, {cpu['percent']:.1f}% uso")
        
        if 'disk' in info:
            disk = info['disk']
            total = SystemMonitor.format_bytes(disk['total'])
            used = SystemMonitor.format_bytes(disk['used'])
            print(f"Disco: {used}/{total} ({disk['percent']:.1f}%)")
        
        print(f"{'='*60}\n")

class ConfigManager:
    """Gestor de configuración con validación"""
    
    @staticmethod
    def validate_config(config: Dict[str, Any]) -> List[str]:
        """Validar configuración y retornar errores"""
        errors = []
        
        # Validar estructura básica
        required_sections = ['system', 'memory', 'nlp_engine', 'personality']
        for section in required_sections:
            if section not in config:
                errors.append(f"Sección requerida '{section}' no encontrada")
        
        # Validar valores específicos
        if 'system' in config:
            system = config['system']
            if 'max_history' in system and not isinstance(system['max_history'], int):
                errors.append("system.max_history debe ser un entero")
        
        if 'memory' in config:
            memory = config['memory']
            for key in ['max_episodic_memories', 'max_semantic_memories']:
                if key in memory and not isinstance(memory[key], int):
                    errors.append(f"memory.{key} debe ser un entero")
        
        return errors
    
    @staticmethod
    def merge_configs(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Fusionar configuraciones recursivamente"""
        result = base.copy()
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = ConfigManager.merge_configs(result[key], value)
            else:
                result[key] = value
        
        return result

class LogFormatter:
    """Formateador de logs para terminal"""
    
    @staticmethod
    def format_log_entry(level: str, message: str, timestamp: Optional[datetime] = None) -> str:
        """Formatear entrada de log"""
        if timestamp is None:
            timestamp = datetime.now()
        
        time_str = timestamp.strftime("%H:%M:%S")
        level_colors = {
            "DEBUG": "\033[36m",    # Cyan
            "INFO": "\033[32m",     # Green
            "WARNING": "\033[33m",  # Yellow
            "ERROR": "\033[31m",    # Red
            "CRITICAL": "\033[35m"  # Magenta
        }
        
        color = level_colors.get(level.upper(), "\033[0m")
        reset = "\033[0m"
        
        return f"{color}[{time_str}] {level.upper():<8}{reset} {message}"

class InteractiveMenu:
    """Menú interactivo para terminal"""
    
    def __init__(self, title: str, options: List[str]):
        self.title = title
        self.options = options
        self.selected = 0
    
    def display(self):
        """Mostrar menú"""
        os.system('clear' if os.name != 'nt' else 'cls')
        
        print(f"\n{self.title}")
        print("=" * len(self.title))
        
        for i, option in enumerate(self.options):
            prefix = "→ " if i == self.selected else "  "
            print(f"{prefix}{option}")
        
        print("\nUsa ↑/↓ para navegar, Enter para seleccionar, 'q' para salir")
    
    def run(self) -> Optional[int]:
        """Ejecutar menú interactivo"""
        try:
            import keyboard
            
            while True:
                self.display()
                
                event = keyboard.read_event()
                if event.event_type == keyboard.KEY_DOWN:
                    if event.name == 'up':
                        self.selected = (self.selected - 1) % len(self.options)
                    elif event.name == 'down':
                        self.selected = (self.selected + 1) % len(self.options)
                    elif event.name == 'enter':
                        return self.selected
                    elif event.name == 'q':
                        return None
        
        except ImportError:
            # Fallback sin keyboard
            self.display()
            try:
                choice = input("\nSelecciona una opción (número): ")
                return int(choice) - 1 if choice.isdigit() else None
            except (ValueError, KeyboardInterrupt):
                return None

def clear_screen():
    """Limpiar pantalla"""
    os.system('clear' if os.name != 'nt' else 'cls')

def wait_for_key(message: str = "Presiona Enter para continuar..."):
    """Esperar a que el usuario presione una tecla"""
    try:
        input(message)
    except KeyboardInterrupt:
        pass

def format_duration(seconds: float) -> str:
    """Formatear duración en formato legible"""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"
