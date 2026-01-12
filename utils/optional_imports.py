"""
Optional Imports - Manejo de dependencias opcionales para Alice v0.1
Proporciona fallbacks cuando las librerías no están disponibles
"""

import sys
import warnings
from typing import Any, Optional

# Flags para indicar qué librerías están disponibles
WHISPER_AVAILABLE = False
NUMPY_AVAILABLE = False

# Stubs para librerías faltantes
class WhisperStub:
    """Stub para whisper cuando no está disponible"""
    
    @staticmethod
    def load_model(name: str):
        raise ImportError("Whisper no está instalado. Instala con: pip install openai-whisper")
    
    @staticmethod
    def transcribe(model, audio):
        raise ImportError("Whisper no está instalado")

class NumpyStub:
    """Stub para numpy cuando no está disponible"""
    
    @staticmethod
    def array(*args, **kwargs):
        raise ImportError("NumPy no está instalado. Instala con: pip install numpy")
    
    @staticmethod
    def mean(*args, **kwargs):
        raise ImportError("NumPy no está instalado")
    
    @staticmethod
    def max(*args, **kwargs):
        raise ImportError("NumPy no está instalado")
    
    @staticmethod
    def min(*args, **kwargs):
        raise ImportError("NumPy no está instalado")

# Intentar importar whisper
try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    whisper = WhisperStub()
    warnings.warn("Whisper no está disponible. Funcionalidad de transcripción limitada.")

# Intentar importar numpy
try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    np = NumpyStub()
    warnings.warn("NumPy no está disponible. Funcionalidad matemática limitada.")

def get_available_libraries() -> dict:
    """Retorna qué librerías están disponibles"""
    return {
        'whisper': WHISPER_AVAILABLE,
        'numpy': NUMPY_AVAILABLE
    }

def require_library(library_name: str) -> bool:
    """Verifica si una librería está disponible"""
    available = get_available_libraries()
    return available.get(library_name, False)

def safe_import(module_name: str, fallback=None):
    """Importa un módulo de forma segura con fallback"""
    try:
        return __import__(module_name)
    except ImportError:
        if fallback is not None:
            return fallback
        raise ImportError(f"Módulo {module_name} no está disponible")
