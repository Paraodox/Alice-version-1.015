
"""
Tests para la integración opcional de OpenAI
Verifica que Alice funcione correctamente con y sin OpenAI
"""

import pytest
import asyncio
import os
import sys
from pathlib import Path
from unittest.mock import Mock, patch, AsyncMock

# Agregar el directorio padre al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.openai_integration import OpenAIIntegration, OpenAIResponse, is_openai_available, get_openai_integration

class TestOpenAIOptional:
    """Tests para verificar que OpenAI es completamente opcional"""
    
    def test_alice_works_without_openai(self):
        """Verifica que Alice funciona sin OpenAI instalado"""
        # Simular que OpenAI no está disponible
        with patch('core.openai_integration.OPENAI_AVAILABLE', False):
            integration = OpenAIIntegration()
            assert not integration.is_available()
            assert not integration.available
    
    def test_openai_availability_detection(self):
        """Verifica la detección correcta de disponibilidad de OpenAI"""
        available = is_openai_available()
        # El resultado depende de si OpenAI está realmente instalado
        assert isinstance(available, bool)
    
    def test_fallback_decision_logic(self):
        """Verifica la lógica de decisión para usar fallback"""
        integration = OpenAIIntegration()
        
        # Casos donde SÍ debe usar fallback
        assert integration.should_use_fallback(None, 0.5) == True
        assert integration.should_use_fallback("", 0.8) == True
        assert integration.should_use_fallback("No sé qué decir", 0.9) == True
        assert integration.should_use_fallback("Respuesta buena", 0.3) == True
        
        # Casos donde NO debe usar fallback
        assert integration.should_use_fallback("Respuesta clara y útil", 0.8) == False
    
    def test_config_loading_without_api_key(self):
        """Verifica manejo seguro cuando no hay API key"""
        # Limpiar variable de entorno
        old_key = os.environ.get('OPENAI_API_KEY')
        if 'OPENAI_API_KEY' in os.environ:
            del os.environ['OPENAI_API_KEY']
        
        try:
            integration = OpenAIIntegration()
            # Debe manejar graciosamente la falta de API key
            assert integration.api_key is None
        finally:
            # Restaurar variable de entorno si existía
            if old_key:
                os.environ['OPENAI_API_KEY'] = old_key
    
    def test_usage_stats_tracking(self):
        """Verifica el seguimiento de estadísticas de uso"""
        integration = OpenAIIntegration()
        
        initial_stats = integration.get_usage_stats()
        assert 'total_requests' in initial_stats
        assert 'successful_requests' in initial_stats
        assert 'failed_requests' in initial_stats
        assert 'total_tokens' in initial_stats
        
        # Verificar que las estadísticas se pueden reiniciar
        integration.reset_usage_stats()
        stats = integration.get_usage_stats()
        assert stats['total_requests'] == 0

class TestOpenAIIntegration:
    """Tests para la integración de OpenAI cuando está disponible"""
    
    @pytest.fixture
    def mock_openai_client(self):
        """Mock del cliente OpenAI para testing"""
        mock_client = AsyncMock()
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "Respuesta de prueba de OpenAI"
        mock_response.usage.total_tokens = 50
        mock_client.chat.completions.create.return_value = mock_response
        return mock_client
    
    @pytest.mark.asyncio
    async def test_openai_response_structure(self, mock_openai_client):
        """Verifica la estructura de respuesta de OpenAI"""
        with patch('core.openai_integration.OPENAI_AVAILABLE', True):
            integration = OpenAIIntegration()
            integration.client = mock_openai_client
            integration.available = True
            
            response = await integration.ask_openai("Test message")
            
            assert isinstance(response, OpenAIResponse)
            assert response.success == True
            assert response.content == "Respuesta de prueba de OpenAI"
            assert response.tokens_used == 50
            assert response.confidence > 0
    
    @pytest.mark.asyncio
    async def test_openai_error_handling(self):
        """Verifica el manejo de errores de OpenAI"""
        with patch('core.openai_integration.OPENAI_AVAILABLE', True):
            integration = OpenAIIntegration()
            # Simular cliente no disponible
            integration.client = None
            integration.available = False
            
            response = await integration.ask_openai("Test message")
            
            assert isinstance(response, OpenAIResponse)
            assert response.success == False
            assert "no está disponible" in response.content
    
    def test_global_instance_management(self):
        """Verifica el manejo de la instancia global"""
        # Limpiar instancia global
        import core.openai_integration
        core.openai_integration._openai_integration = None
        
        # Obtener instancia
        instance1 = get_openai_integration()
        instance2 = get_openai_integration()
        
        # Debe ser la misma instancia (singleton)
        if is_openai_available():
            assert instance1 is instance2
        else:
            assert instance1 is None
            assert instance2 is None

class TestOpenAIFallbackIntegration:
    """Tests para la integración del fallback en el sistema principal"""
    
    def test_fallback_integration_points(self):
        """Verifica los puntos de integración del fallback"""
        # Este test verifica que los puntos de integración estén definidos
        # Los tests reales de integración se harán después de modificar response_generator
        
        integration = OpenAIIntegration()
        
        # Verificar que los métodos necesarios existen
        assert hasattr(integration, 'should_use_fallback')
        assert hasattr(integration, 'ask_openai')
        assert hasattr(integration, 'is_available')
        
        # Verificar que el fallback se puede deshabilitar
        integration.config['fallback_enabled'] = False
        assert integration.should_use_fallback("test", 0.1) == False

if __name__ == "__main__":
    # Ejecutar tests básicos sin pytest
    print("Ejecutando tests básicos de OpenAI Integration...")
    
    # Test básico de disponibilidad
    print(f"OpenAI disponible: {is_openai_available()}")
    
    # Test básico de integración
    integration = OpenAIIntegration()
    print(f"Integración inicializada: {integration.is_available()}")
    
    # Test de lógica de fallback
    should_fallback = integration.should_use_fallback("No sé", 0.3)
    print(f"Debe usar fallback para respuesta incierta: {should_fallback}")
    
    should_not_fallback = integration.should_use_fallback("Respuesta clara", 0.9)
    print(f"Debe usar fallback para respuesta clara: {should_not_fallback}")
    
    print("Tests básicos completados!")
