
"""
Settings - Configuraciones principales de Alice
"""

import os
from typing import Dict, Any
from pathlib import Path

from utils.helpers import load_json_file, save_json_file, deep_merge_dicts

# Configuración por defecto
DEFAULT_CONFIG = {
    "system": {
        "name": "Alice",
        "version": "1.0.0",
        "max_history": 1000,
        "auto_save": True,
        "save_interval": 300  # 5 minutos
    },
    "logging": {
        "level": "INFO",
        "file": "logs/alice.log",
        "max_file_size": 10485760,  # 10MB
        "backup_count": 5,
        "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    },
    "voice": {
        "enabled": True,
        "model": "base",
        "language": "es",
        "confidence_threshold": 0.7,
        "wake_word": "alice",
        "continuous_listening": False
    },
    "nlp": {
        "language": "es",
        "confidence_threshold": 0.7,
        "max_context_length": 1000,
        "enable_learning": True
    },
    "computer": {
        "screenshot_interval": 0.5,
        "click_delay": 0.1,
        "type_delay": 0.05,
        "safe_mode": True,
        "auto_screenshot": False
    },
    "multimedia": {
        "download_path": "data/downloads",
        "whisper_model": "base",
        "max_video_duration": 3600,  # 1 hora
        "auto_transcribe": True,
        "keep_downloads": True
    },
    "games": {
        "mode": "low_resource",
        "capture_interval": 1.0,
        "ocr_enabled": True,
        "auto_detect_games": False,
        "save_screenshots": False
    },
    "unity": {
        "host": "localhost",
        "port": 12345,
        "buffer_size": 4096,
        "heartbeat_interval": 5.0,
        "auto_reconnect": True,
        "connection_timeout": 10.0
    },
    "paths": {
        "data": "data",
        "logs": "logs",
        "models": "models",
        "downloads": "data/downloads",
        "screenshots": "data/screenshots",
        "configs": "config"
    },
    "performance": {
        "max_cpu_usage": 80,
        "max_memory_usage": 1024,  # MB
        "enable_monitoring": True,
        "optimization_mode": "balanced"  # "performance", "balanced", "efficiency"
    },
    "security": {
        "enable_safe_mode": True,
        "allowed_file_types": [".txt", ".json", ".yaml", ".yml", ".log"],
        "blocked_commands": ["rm", "del", "format", "shutdown"],
        "max_file_size": 104857600  # 100MB
    }
}

class Settings:
    """Gestor de configuraciones de Alice"""
    
    def __init__(self, config_file: str = "config/alice_config.json"):
        self.config_file = Path(config_file)
        self.config = DEFAULT_CONFIG.copy()
        
        # Crear directorio de configuración si no existe
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Cargar configuración personalizada
        self.load_config()
    
    def load_config(self):
        """Carga la configuración desde archivo"""
        if self.config_file.exists():
            try:
                user_config = load_json_file(self.config_file)
                if user_config:
                    self.config = deep_merge_dicts(self.config, user_config)
            except Exception as e:
                print(f"Error cargando configuración: {e}")
        else:
            # Crear archivo de configuración por defecto
            self.save_config()
    
    def save_config(self):
        """Guarda la configuración actual a archivo"""
        try:
            save_json_file(self.config, self.config_file)
        except Exception as e:
            print(f"Error guardando configuración: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Obtiene un valor de configuración usando notación de punto"""
        keys = key.split('.')
        current = self.config
        
        for k in keys:
            if isinstance(current, dict) and k in current:
                current = current[k]
            else:
                return default
        
        return current
    
    def set(self, key: str, value: Any):
        """Establece un valor de configuración usando notación de punto"""
        keys = key.split('.')
        current = self.config
        
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]
        
        current[keys[-1]] = value
    
    def update(self, config_dict: Dict[str, Any]):
        """Actualiza múltiples configuraciones"""
        self.config = deep_merge_dicts(self.config, config_dict)
    
    def reset_to_default(self):
        """Resetea la configuración a valores por defecto"""
        self.config = DEFAULT_CONFIG.copy()
        self.save_config()
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """Obtiene una sección completa de configuración"""
        return self.config.get(section, {})
    
    def validate_config(self) -> bool:
        """Valida que la configuración sea correcta"""
        try:
            # Validar secciones requeridas
            required_sections = ['system', 'logging', 'paths']
            for section in required_sections:
                if section not in self.config:
                    return False
            
            # Validar tipos de datos críticos
            if not isinstance(self.config['system']['max_history'], int):
                return False
            
            if not isinstance(self.config['logging']['level'], str):
                return False
            
            # Validar rutas
            for path_key, path_value in self.config['paths'].items():
                if not isinstance(path_value, str):
                    return False
            
            return True
            
        except Exception:
            return False
    
    def create_directories(self):
        """Crea los directorios necesarios según la configuración"""
        try:
            paths = self.config.get('paths', {})
            for path_name, path_value in paths.items():
                Path(path_value).mkdir(parents=True, exist_ok=True)
        except Exception as e:
            print(f"Error creando directorios: {e}")
    
    def get_full_path(self, path_key: str) -> Path:
        """Obtiene la ruta completa para una clave de path"""
        path_value = self.get(f'paths.{path_key}', '')
        return Path(path_value) if path_value else Path('.')
    
    def is_development_mode(self) -> bool:
        """Verifica si está en modo desarrollo"""
        return os.getenv('ALICE_DEV_MODE', '').lower() in ('true', '1', 'yes')
    
    def get_environment_overrides(self) -> Dict[str, Any]:
        """Obtiene configuraciones desde variables de entorno"""
        overrides = {}
        
        # Mapeo de variables de entorno a configuraciones
        env_mappings = {
            'ALICE_LOG_LEVEL': 'logging.level',
            'ALICE_VOICE_ENABLED': 'voice.enabled',
            'ALICE_UNITY_PORT': 'unity.port',
            'ALICE_SAFE_MODE': 'computer.safe_mode',
            'ALICE_MAX_HISTORY': 'system.max_history'
        }
        
        for env_var, config_key in env_mappings.items():
            env_value = os.getenv(env_var)
            if env_value:
                # Convertir tipos según sea necesario
                if config_key.endswith('.enabled') or config_key.endswith('.safe_mode'):
                    env_value = env_value.lower() in ('true', '1', 'yes')
                elif config_key.endswith('.port') or config_key.endswith('.max_history'):
                    try:
                        env_value = int(env_value)
                    except ValueError:
                        continue
                
                # Establecer valor usando notación de punto
                keys = config_key.split('.')
                current = overrides
                for k in keys[:-1]:
                    if k not in current:
                        current[k] = {}
                    current = current[k]
                current[keys[-1]] = env_value
        
        return overrides
    
    def apply_environment_overrides(self):
        """Aplica configuraciones desde variables de entorno"""
        overrides = self.get_environment_overrides()
        if overrides:
            self.update(overrides)
    
    def to_dict(self) -> Dict[str, Any]:
        """Retorna la configuración completa como diccionario"""
        return self.config.copy()

# Instancia global de configuración
_settings_instance = None

def load_config(config_file: str = None) -> Dict[str, Any]:
    """Carga y retorna la configuración de Alice"""
    global _settings_instance
    
    if _settings_instance is None:
        config_file = config_file or "config/alice_config.json"
        _settings_instance = Settings(config_file)
        
        # Aplicar overrides de variables de entorno
        _settings_instance.apply_environment_overrides()
        
        # Crear directorios necesarios
        _settings_instance.create_directories()
        
        # Validar configuración
        if not _settings_instance.validate_config():
            print("Advertencia: Configuración inválida, usando valores por defecto")
    
    return _settings_instance.to_dict()

def get_settings() -> Settings:
    """Obtiene la instancia de configuración"""
    global _settings_instance
    
    if _settings_instance is None:
        load_config()
    
    return _settings_instance

def reload_config():
    """Recarga la configuración desde archivo"""
    global _settings_instance
    
    if _settings_instance:
        _settings_instance.load_config()
        _settings_instance.apply_environment_overrides()

def save_config():
    """Guarda la configuración actual"""
    global _settings_instance
    
    if _settings_instance:
        _settings_instance.save_config()
