
"""
Tests para NLP Processor
"""

import pytest
import asyncio
from core.nlp_processor import NLPProcessor, IntentType

@pytest.fixture
def nlp_config():
    return {
        'language': 'es',
        'confidence_threshold': 0.7
    }

@pytest.fixture
async def nlp_processor(nlp_config):
    processor = NLPProcessor(nlp_config)
    await processor.initialize()
    return processor

@pytest.mark.asyncio
async def test_nlp_processor_initialization(nlp_config):
    """Test que el procesador NLP se inicializa correctamente"""
    processor = NLPProcessor(nlp_config)
    await processor.initialize()
    
    assert processor.initialized
    assert processor.language == 'es'
    assert processor.confidence_threshold == 0.7

@pytest.mark.asyncio
async def test_computer_control_commands(nlp_processor):
    """Test comandos de control de computadora"""
    
    # Test comando de clic
    result = await nlp_processor.process_command("clic 100 200")
    assert result['type'] == 'computer_control'
    assert result['action'] == 'click'
    assert result['entities']['coordinates'] == [100, 200]
    
    # Test comando de escritura
    result = await nlp_processor.process_command('escribir "hola mundo"')
    assert result['type'] == 'computer_control'
    assert result['action'] == 'type'
    assert result['entities']['text_to_type'] == 'hola mundo'
    
    # Test abrir aplicación
    result = await nlp_processor.process_command("abrir notepad")
    assert result['type'] == 'computer_control'
    assert result['action'] == 'open_application'
    assert result['entities']['application'] == 'notepad'

@pytest.mark.asyncio
async def test_system_commands(nlp_processor):
    """Test comandos del sistema"""
    
    # Test comando de estado
    result = await nlp_processor.process_command("estado")
    assert result['type'] == 'system_command'
    assert result['action'] == 'get_status'
    
    # Test comando de ayuda
    result = await nlp_processor.process_command("ayuda")
    assert result['type'] == 'system_command'
    assert result['action'] == 'show_help'

@pytest.mark.asyncio
async def test_conversation_commands(nlp_processor):
    """Test comandos de conversación"""
    
    # Test saludo
    result = await nlp_processor.process_command("hola")
    assert result['type'] == 'conversation'
    assert result['action'] == 'greet'
    
    # Test agradecimiento
    result = await nlp_processor.process_command("gracias")
    assert result['type'] == 'conversation'
    assert result['action'] == 'thank'

@pytest.mark.asyncio
async def test_unknown_commands(nlp_processor):
    """Test comandos desconocidos"""
    
    result = await nlp_processor.process_command("comando inexistente xyz")
    assert result['type'] == 'unknown'
    assert result['action'] == 'unknown'
    assert result['confidence'] < 0.7

@pytest.mark.asyncio
async def test_text_normalization(nlp_processor):
    """Test normalización de texto"""
    
    # Test con texto en mayúsculas
    result = await nlp_processor.process_command("CLIC 100 200")
    assert result['type'] == 'computer_control'
    
    # Test con espacios extra
    result = await nlp_processor.process_command("  clic   100   200  ")
    assert result['type'] == 'computer_control'
    assert result['entities']['coordinates'] == [100, 200]

@pytest.mark.asyncio
async def test_entity_extraction(nlp_processor):
    """Test extracción de entidades"""
    
    # Test coordenadas
    result = await nlp_processor.process_command("clic en 150 300")
    assert 'coordinates' in result['entities']
    assert result['entities']['coordinates'] == [150, 300]
    
    # Test texto con comillas
    result = await nlp_processor.process_command('escribir "texto de prueba"')
    assert 'text_to_type' in result['entities']
    assert result['entities']['text_to_type'] == 'texto de prueba'

def test_get_supported_commands(nlp_processor):
    """Test obtener comandos soportados"""
    commands = nlp_processor.get_supported_commands()
    
    assert 'computer_control' in commands
    assert 'system_command' in commands
    assert 'conversation' in commands
    
    # Verificar que hay comandos en cada categoría
    assert len(commands['computer_control']) > 0
    assert len(commands['system_command']) > 0
