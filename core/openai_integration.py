
"""
OpenAI Integration - Módulo opcional para integración con OpenAI API
Este módulo es completamente opcional y removible sin afectar el funcionamiento de Alice
"""

import os
import json
import time
import asyncio
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass
from pathlib import Path

# Importación opcional de OpenAI
try:
    import openai
    from openai import AsyncOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    openai = None
    AsyncOpenAI = None
    OPENAI_AVAILABLE = False

try:
    from utils.logger import get_logger
except ImportError:
    import sys
    sys.path.append(str(Path(__file__).parent.parent))
    from utils.logger import get_logger

@dataclass
class OpenAIResponse:
    """Estructura para respuestas de OpenAI"""
    content: str
    confidence: float
    tokens_used: int
    model_used: str
    timestamp: float
    success: bool
    error_message: Optional[str] = None

class OpenAIIntegration:
    """
    Integración opcional con OpenAI API
    Funciona como sistema de fallback cuando Alice no puede responder adecuadamente
    """
    
    def __init__(self, config_path: Optional[str] = None):
        self.logger = get_logger(__name__)
        self.available = OPENAI_AVAILABLE
        self.client = None
        self.config = {}
        self.api_key = None
        self.usage_stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'total_tokens': 0
        }
        
        if self.available:
            self._load_config(config_path)
            self._initialize_client()
        else:
            self.logger.info("OpenAI no está disponible - Alice funcionará en modo offline")
    
    def _load_config(self, config_path: Optional[str] = None):
        """Carga la configuración de OpenAI de forma segura"""
        try:
            # Buscar API key en variables de entorno primero
            self.api_key = os.getenv('OPENAI_API_KEY')
            
            # Si no está en env, buscar en archivo de configuración
            if not self.api_key and config_path:
                config_file = Path(config_path)
                if config_file.exists():
                    with open(config_file, 'r') as f:
                        env_config = {}
                        for line in f:
                            if '=' in line and not line.strip().startswith('#'):
                                key, value = line.strip().split('=', 1)
                                env_config[key] = value.strip('"\'')
                        self.api_key = env_config.get('OPENAI_API_KEY')
            
            # Configuración por defecto
            self.config = {
                'model': 'gpt-3.5-turbo',
                'max_tokens': 150,
                'temperature': 0.7,
                'timeout': 30,
                'max_retries': 3,
                'fallback_enabled': True,
                'confidence_threshold': 0.6,
                'alice_personality_prompt': """Eres Alice, un asistente virtual inteligente y amigable. 
                Mantén tu personalidad cálida, curiosa y servicial. Responde de manera natural y conversacional."""
            }
            
            self.logger.info("Configuración de OpenAI cargada exitosamente")
            
        except Exception as e:
            self.logger.error(f"Error cargando configuración de OpenAI: {e}")
            self.available = False
    
    def _initialize_client(self):
        """Inicializa el cliente de OpenAI si está disponible"""
        if not self.available or not self.api_key:
            self.logger.warning("No se puede inicializar cliente OpenAI - API key no disponible")
            self.available = False
            return
        
        try:
            self.client = AsyncOpenAI(api_key=self.api_key)
            self.logger.info("Cliente OpenAI inicializado exitosamente")
        except Exception as e:
            self.logger.error(f"Error inicializando cliente OpenAI: {e}")
            self.available = False
    
    def is_available(self) -> bool:
        """Verifica si OpenAI está disponible y configurado"""
        return self.available and self.client is not None
    
    def should_use_fallback(self, alice_response: Optional[str], confidence: float) -> bool:
        """
        Determina si se debe usar OpenAI como fallback
        
        Args:
            alice_response: Respuesta generada por Alice
            confidence: Nivel de confianza de Alice en su respuesta
            
        Returns:
            bool: True si se debe usar OpenAI como fallback
        """
        if not self.is_available() or not self.config.get('fallback_enabled', True):
            return False
        
        # Criterios para usar fallback
        if alice_response is None or alice_response.strip() == "":
            return True
        
        if confidence < self.config.get('confidence_threshold', 0.6):
            return True
        
        # Detectar respuestas genéricas o de baja calidad
        generic_responses = [
            "no entiendo", "no sé", "no puedo", "disculpa", 
            "lo siento", "no tengo información", "no estoy segura"
        ]
        
        if any(phrase in alice_response.lower() for phrase in generic_responses):
            return True
        
        return False
    
    async def ask_openai(self, 
                        user_message: str, 
                        context: Optional[Dict[str, Any]] = None,
                        alice_attempt: Optional[str] = None) -> OpenAIResponse:
        """
        Consulta a OpenAI con el contexto de Alice
        
        Args:
            user_message: Mensaje del usuario
            context: Contexto adicional de la conversación
            alice_attempt: Intento previo de respuesta de Alice
            
        Returns:
            OpenAIResponse: Respuesta estructurada de OpenAI
        """
        if not self.is_available():
            return OpenAIResponse(
                content="OpenAI no está disponible",
                confidence=0.0,
                tokens_used=0,
                model_used="none",
                timestamp=time.time(),
                success=False,
                error_message="OpenAI no disponible"
            )
        
        try:
            # Construir prompt con personalidad de Alice
            system_prompt = self.config['alice_personality_prompt']
            
            if alice_attempt:
                system_prompt += f"\n\nAlice intentó responder: '{alice_attempt}' pero no estaba segura. Mejora esta respuesta manteniendo el estilo de Alice."
            
            if context:
                system_prompt += f"\n\nContexto adicional: {json.dumps(context, ensure_ascii=False)}"
            
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ]
            
            # Realizar consulta con reintentos
            for attempt in range(self.config.get('max_retries', 3)):
                try:
                    response = await self.client.chat.completions.create(
                        model=self.config['model'],
                        messages=messages,
                        max_tokens=self.config['max_tokens'],
                        temperature=self.config['temperature'],
                        timeout=self.config['timeout']
                    )
                    
                    # Extraer respuesta
                    content = response.choices[0].message.content
                    tokens_used = response.usage.total_tokens
                    
                    # Actualizar estadísticas
                    self.usage_stats['total_requests'] += 1
                    self.usage_stats['successful_requests'] += 1
                    self.usage_stats['total_tokens'] += tokens_used
                    
                    self.logger.info(f"Respuesta OpenAI obtenida exitosamente - Tokens: {tokens_used}")
                    
                    return OpenAIResponse(
                        content=content,
                        confidence=0.8,  # Asumimos alta confianza de OpenAI
                        tokens_used=tokens_used,
                        model_used=self.config['model'],
                        timestamp=time.time(),
                        success=True
                    )
                    
                except openai.RateLimitError as e:
                    self.logger.warning(f"Rate limit alcanzado, reintentando en {2 ** attempt} segundos")
                    await asyncio.sleep(2 ** attempt)
                    continue
                    
                except openai.APITimeoutError as e:
                    self.logger.warning(f"Timeout en intento {attempt + 1}")
                    if attempt == self.config.get('max_retries', 3) - 1:
                        raise
                    continue
                    
        except Exception as e:
            self.logger.error(f"Error consultando OpenAI: {e}")
            self.usage_stats['total_requests'] += 1
            self.usage_stats['failed_requests'] += 1
            
            return OpenAIResponse(
                content="Error consultando OpenAI",
                confidence=0.0,
                tokens_used=0,
                model_used=self.config['model'],
                timestamp=time.time(),
                success=False,
                error_message=str(e)
            )
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Retorna estadísticas de uso de OpenAI"""
        return self.usage_stats.copy()
    
    def reset_usage_stats(self):
        """Reinicia las estadísticas de uso"""
        self.usage_stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'total_tokens': 0
        }
        self.logger.info("Estadísticas de uso de OpenAI reiniciadas")

# Instancia global opcional
_openai_integration = None

def get_openai_integration(config_path: Optional[str] = None) -> Optional[OpenAIIntegration]:
    """
    Obtiene la instancia global de OpenAI Integration
    Retorna None si OpenAI no está disponible
    """
    global _openai_integration
    
    if _openai_integration is None and OPENAI_AVAILABLE:
        _openai_integration = OpenAIIntegration(config_path)
    
    return _openai_integration if OPENAI_AVAILABLE else None

def is_openai_available() -> bool:
    """Verifica si OpenAI está disponible en el sistema"""
    return OPENAI_AVAILABLE
