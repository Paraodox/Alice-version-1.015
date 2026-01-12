
"""
Helpers - Funciones de utilidad general para Alice
"""

import os
import json
import time
import hashlib
import asyncio
from typing import Any, Dict, List, Optional, Union
from pathlib import Path
from datetime import datetime, timedelta

def ensure_directory(path: Union[str, Path]) -> Path:
    """Asegura que un directorio exista"""
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path

def safe_filename(filename: str) -> str:
    """Convierte un string en un nombre de archivo seguro"""
    # Remover caracteres peligrosos
    safe_chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_. "
    safe_name = "".join(c for c in filename if c in safe_chars)
    
    # Limitar longitud
    if len(safe_name) > 200:
        safe_name = safe_name[:200]
    
    return safe_name.strip()

def load_json_file(file_path: Union[str, Path]) -> Optional[Dict[str, Any]]:
    """Carga un archivo JSON de forma segura"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return None

def save_json_file(data: Dict[str, Any], file_path: Union[str, Path]) -> bool:
    """Guarda datos en un archivo JSON"""
    try:
        # Asegurar que el directorio existe
        ensure_directory(Path(file_path).parent)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception:
        return False

def get_file_hash(file_path: Union[str, Path]) -> Optional[str]:
    """Obtiene el hash MD5 de un archivo"""
    try:
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except Exception:
        return None

def format_file_size(size_bytes: int) -> str:
    """Formatea un tamaño de archivo en bytes a formato legible"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"

def format_duration(seconds: float) -> str:
    """Formatea una duración en segundos a formato legible"""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"

def timestamp_to_datetime(timestamp: float) -> datetime:
    """Convierte un timestamp a datetime"""
    return datetime.fromtimestamp(timestamp)

def datetime_to_timestamp(dt: datetime) -> float:
    """Convierte un datetime a timestamp"""
    return dt.timestamp()

def is_recent(timestamp: float, max_age_seconds: int = 3600) -> bool:
    """Verifica si un timestamp es reciente"""
    current_time = time.time()
    return (current_time - timestamp) <= max_age_seconds

def retry_async(max_attempts: int = 3, delay: float = 1.0):
    """Decorador para reintentar funciones asíncronas"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        await asyncio.sleep(delay * (attempt + 1))
                    continue
            
            raise last_exception
        return wrapper
    return decorator

def retry_sync(max_attempts: int = 3, delay: float = 1.0):
    """Decorador para reintentar funciones síncronas"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        time.sleep(delay * (attempt + 1))
                    continue
            
            raise last_exception
        return wrapper
    return decorator

def debounce(wait_time: float):
    """Decorador para debounce de funciones"""
    def decorator(func):
        last_called = [0.0]
        
        def wrapper(*args, **kwargs):
            current_time = time.time()
            if current_time - last_called[0] >= wait_time:
                last_called[0] = current_time
                return func(*args, **kwargs)
        return wrapper
    return decorator

def throttle(rate_limit: float):
    """Decorador para throttle de funciones (máximo una llamada por rate_limit segundos)"""
    def decorator(func):
        last_called = [0.0]
        
        def wrapper(*args, **kwargs):
            current_time = time.time()
            time_since_last = current_time - last_called[0]
            
            if time_since_last >= rate_limit:
                last_called[0] = current_time
                return func(*args, **kwargs)
            else:
                # Esperar el tiempo restante
                sleep_time = rate_limit - time_since_last
                time.sleep(sleep_time)
                last_called[0] = time.time()
                return func(*args, **kwargs)
        return wrapper
    return decorator

class Timer:
    """Contexto para medir tiempo de ejecución"""
    
    def __init__(self, name: str = "Operation"):
        self.name = name
        self.start_time = None
        self.end_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = time.time()
        duration = self.end_time - self.start_time
        print(f"{self.name} took {duration:.3f} seconds")
    
    @property
    def elapsed(self) -> float:
        """Tiempo transcurrido"""
        if self.start_time is None:
            return 0.0
        
        end = self.end_time if self.end_time else time.time()
        return end - self.start_time

class RateLimiter:
    """Limitador de tasa para operaciones"""
    
    def __init__(self, max_calls: int, time_window: float):
        self.max_calls = max_calls
        self.time_window = time_window
        self.calls = []
    
    def can_proceed(self) -> bool:
        """Verifica si se puede proceder con la operación"""
        current_time = time.time()
        
        # Limpiar llamadas antiguas
        self.calls = [call_time for call_time in self.calls 
                     if current_time - call_time < self.time_window]
        
        # Verificar si se puede hacer la llamada
        if len(self.calls) < self.max_calls:
            self.calls.append(current_time)
            return True
        
        return False
    
    def wait_time(self) -> float:
        """Tiempo que hay que esperar para la próxima llamada"""
        if not self.calls:
            return 0.0
        
        current_time = time.time()
        oldest_call = min(self.calls)
        
        return max(0.0, self.time_window - (current_time - oldest_call))

def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """Divide una lista en chunks de tamaño específico"""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]

def flatten_dict(d: Dict[str, Any], parent_key: str = '', sep: str = '.') -> Dict[str, Any]:
    """Aplana un diccionario anidado"""
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)

def unflatten_dict(d: Dict[str, Any], sep: str = '.') -> Dict[str, Any]:
    """Desaplana un diccionario"""
    result = {}
    for key, value in d.items():
        keys = key.split(sep)
        current = result
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]
        current[keys[-1]] = value
    return result

def deep_merge_dicts(dict1: Dict[str, Any], dict2: Dict[str, Any]) -> Dict[str, Any]:
    """Fusiona dos diccionarios de forma profunda"""
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge_dicts(result[key], value)
        else:
            result[key] = value
    
    return result

def sanitize_string(text: str, max_length: int = None) -> str:
    """Sanitiza un string removiendo caracteres problemáticos"""
    if not text:
        return ""
    
    # Remover caracteres de control
    sanitized = ''.join(char for char in text if ord(char) >= 32 or char in '\n\r\t')
    
    # Limitar longitud si se especifica
    if max_length and len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized.strip()

def extract_numbers(text: str) -> List[float]:
    """Extrae todos los números de un texto"""
    import re
    pattern = r'-?\d+\.?\d*'
    matches = re.findall(pattern, text)
    return [float(match) for match in matches if match]

def extract_urls(text: str) -> List[str]:
    """Extrae URLs de un texto"""
    import re
    url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    return re.findall(url_pattern, text)

def is_valid_email(email: str) -> bool:
    """Valida si un string es un email válido"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def generate_unique_id() -> str:
    """Genera un ID único basado en timestamp y hash"""
    timestamp = str(time.time())
    hash_obj = hashlib.md5(timestamp.encode())
    return hash_obj.hexdigest()[:12]

class ConfigManager:
    """Gestor de configuración simple"""
    
    def __init__(self, config_file: Union[str, Path]):
        self.config_file = Path(config_file)
        self._config = {}
        self.load()
    
    def load(self):
        """Carga la configuración desde archivo"""
        if self.config_file.exists():
            self._config = load_json_file(self.config_file) or {}
    
    def save(self):
        """Guarda la configuración a archivo"""
        save_json_file(self._config, self.config_file)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Obtiene un valor de configuración"""
        keys = key.split('.')
        current = self._config
        
        for k in keys:
            if isinstance(current, dict) and k in current:
                current = current[k]
            else:
                return default
        
        return current
    
    def set(self, key: str, value: Any):
        """Establece un valor de configuración"""
        keys = key.split('.')
        current = self._config
        
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]
        
        current[keys[-1]] = value
    
    def update(self, config_dict: Dict[str, Any]):
        """Actualiza la configuración con un diccionario"""
        self._config = deep_merge_dicts(self._config, config_dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Retorna la configuración como diccionario"""
        return self._config.copy()
