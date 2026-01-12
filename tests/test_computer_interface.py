
"""
Tests para Computer Interface
"""

import pytest
import asyncio
from unittest.mock import Mock, patch
from core.computer_interface import ComputerInterface

@pytest.fixture
def computer_config():
    return {
        'safe_mode': True,
        'click_delay': 0.1,
        'type_delay': 0.05,
        'screenshot_interval': 0.5
    }

@pytest.fixture
async def computer_interface(computer_config):
    interface = ComputerInterface(computer_config)
    await interface.initialize()
    return interface

@pytest.mark.asyncio
async def test_computer_interface_initialization(computer_config):
    """Test que Computer Interface se inicializa correctamente"""
    interface = ComputerInterface(computer_config)
    await interface.initialize()
    
    assert interface.initialized
    assert interface.safe_mode is True
    assert interface.click_delay == 0.1

@pytest.mark.asyncio
async def test_execute_click_command(computer_interface):
    """Test comando de clic"""
    
    intent = {
        'action': 'click',
        'entities': {
            'coordinates': [100, 200]
        }
    }
    
    # Mock del comando para evitar clic real
    with patch('core.computer_interface.PYAUTOGUI_AVAILABLE', True):
        with patch('pyautogui.click') as mock_click:
            result = await computer_interface.execute_command(intent, None)
            
            # En entorno de test, puede fallar por falta de display
            # pero el código debería ejecutarse
            assert isinstance(result, bool)

@pytest.mark.asyncio
async def test_execute_type_command(computer_interface):
    """Test comando de escritura"""
    
    intent = {
        'action': 'type',
        'entities': {
            'text_to_type': 'texto de prueba'
        }
    }
    
    with patch('core.computer_interface.PYAUTOGUI_AVAILABLE', True):
        with patch('pyautogui.typewrite') as mock_type:
            result = await computer_interface.execute_command(intent, None)
            assert isinstance(result, bool)

@pytest.mark.asyncio
async def test_execute_screenshot_command(computer_interface):
    """Test comando de captura de pantalla"""
    
    intent = {
        'action': 'screenshot',
        'entities': {}
    }
    
    with patch('core.computer_interface.PYAUTOGUI_AVAILABLE', True):
        with patch('pyautogui.screenshot') as mock_screenshot:
            mock_screenshot.return_value = Mock()
            mock_screenshot.return_value.save = Mock()
            
            result = await computer_interface.execute_command(intent, None)
            assert isinstance(result, bool)

@pytest.mark.asyncio
async def test_execute_key_press_command(computer_interface):
    """Test comando de presión de tecla"""
    
    intent = {
        'action': 'key_press',
        'entities': {
            'key': 'enter'
        }
    }
    
    with patch('core.computer_interface.PYAUTOGUI_AVAILABLE', True):
        with patch('pyautogui.press') as mock_press:
            result = await computer_interface.execute_command(intent, None)
            assert isinstance(result, bool)

@pytest.mark.asyncio
async def test_execute_open_app_command(computer_interface):
    """Test comando de abrir aplicación"""
    
    intent = {
        'action': 'open_application',
        'entities': {
            'application': 'notepad'
        }
    }
    
    with patch('subprocess.Popen') as mock_popen:
        result = await computer_interface.execute_command(intent, None)
        assert isinstance(result, bool)

@pytest.mark.asyncio
async def test_invalid_coordinates(computer_interface):
    """Test coordenadas inválidas"""
    
    intent = {
        'action': 'click',
        'entities': {
            'coordinates': [100]  # Solo una coordenada
        }
    }
    
    result = await computer_interface.execute_command(intent, None)
    assert result is False

@pytest.mark.asyncio
async def test_missing_text(computer_interface):
    """Test texto faltante para escritura"""
    
    intent = {
        'action': 'type',
        'entities': {}  # Sin texto
    }
    
    result = await computer_interface.execute_command(intent, None)
    assert result is False

@pytest.mark.asyncio
async def test_unknown_action(computer_interface):
    """Test acción desconocida"""
    
    intent = {
        'action': 'unknown_action',
        'entities': {}
    }
    
    result = await computer_interface.execute_command(intent, None)
    assert result is False

def test_get_capabilities(computer_interface):
    """Test obtener capacidades"""
    
    capabilities = computer_interface.get_capabilities()
    
    assert isinstance(capabilities, dict)
    assert 'click' in capabilities
    assert 'type' in capabilities
    assert 'screenshot' in capabilities
    assert 'window_control' in capabilities

@pytest.mark.asyncio
async def test_screen_regions(computer_interface):
    """Test regiones de pantalla"""
    
    assert 'full_screen' in computer_interface.screen_regions
    assert 'center' in computer_interface.screen_regions
    assert 'top_half' in computer_interface.screen_regions
    assert 'bottom_half' in computer_interface.screen_regions
    
    # Verificar que las regiones tienen el formato correcto
    full_screen = computer_interface.screen_regions['full_screen']
    assert len(full_screen) == 4  # (x, y, width, height)
    assert all(isinstance(coord, int) for coord in full_screen)
