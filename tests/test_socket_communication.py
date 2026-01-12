
"""
Tests para Socket Communication
"""

import pytest
import asyncio
import json
from unittest.mock import Mock, patch, AsyncMock
from core.socket_communication import SocketCommunication, MessageType, SocketMessage

@pytest.fixture
def socket_config():
    return {
        'host': 'localhost',
        'port': 12347,  # Puerto diferente para tests
        'buffer_size': 4096,
        'heartbeat_interval': 1.0
    }

@pytest.fixture
async def socket_comm(socket_config):
    comm = SocketCommunication(socket_config)
    # No inicializar automáticamente para evitar conflictos en tests
    return comm

@pytest.mark.asyncio
async def test_socket_communication_initialization(socket_config):
    """Test que Socket Communication se inicializa correctamente"""
    comm = SocketCommunication(socket_config)
    
    assert comm.host == 'localhost'
    assert comm.port == 12347
    assert comm.buffer_size == 4096
    assert comm.heartbeat_interval == 1.0
    assert comm.connected is False
    assert comm.running is False

@pytest.mark.asyncio
async def test_message_creation():
    """Test creación de mensajes"""
    
    message = SocketMessage(
        type=MessageType.STATE_UPDATE,
        data={'state': 'idle'},
        timestamp=123456789.0
    )
    
    assert message.type == MessageType.STATE_UPDATE
    assert message.data == {'state': 'idle'}
    assert message.timestamp == 123456789.0

@pytest.mark.asyncio
async def test_send_state_update(socket_comm):
    """Test envío de actualización de estado"""
    
    state_data = {
        'state': 'processing',
        'last_activity': 123456789.0
    }
    
    await socket_comm.send_state_update(state_data)
    
    # Verificar que el mensaje se agregó a la cola
    assert socket_comm.outgoing_queue.qsize() == 1
    
    # Obtener el mensaje de la cola
    message = await socket_comm.outgoing_queue.get()
    assert message.type == MessageType.STATE_UPDATE
    assert message.data == state_data

@pytest.mark.asyncio
async def test_send_animation_command(socket_comm):
    """Test envío de comando de animación"""
    
    await socket_comm.send_animation_command('wave', {'speed': 1.0})
    
    assert socket_comm.outgoing_queue.qsize() == 1
    
    message = await socket_comm.outgoing_queue.get()
    assert message.type == MessageType.ANIMATION
    assert message.data['animation'] == 'wave'
    assert message.data['parameters'] == {'speed': 1.0}

@pytest.mark.asyncio
async def test_send_expression_command(socket_comm):
    """Test envío de comando de expresión"""
    
    await socket_comm.send_expression_command('happy', 0.8)
    
    assert socket_comm.outgoing_queue.qsize() == 1
    
    message = await socket_comm.outgoing_queue.get()
    assert message.type == MessageType.EXPRESSION
    assert message.data['expression'] == 'happy'
    assert message.data['intensity'] == 0.8

@pytest.mark.asyncio
async def test_send_voice_command(socket_comm):
    """Test envío de comando de voz"""
    
    await socket_comm.send_voice_command('Hola mundo', {'volume': 0.8})
    
    assert socket_comm.outgoing_queue.qsize() == 1
    
    message = await socket_comm.outgoing_queue.get()
    assert message.type == MessageType.VOICE
    assert message.data['text'] == 'Hola mundo'
    assert message.data['settings'] == {'volume': 0.8}

@pytest.mark.asyncio
async def test_send_heartbeat(socket_comm):
    """Test envío de heartbeat"""
    
    await socket_comm.send_heartbeat()
    
    assert socket_comm.outgoing_queue.qsize() == 1
    
    message = await socket_comm.outgoing_queue.get()
    assert message.type == MessageType.HEARTBEAT
    assert message.data['status'] == 'alive'

@pytest.mark.asyncio
async def test_message_handler_registration(socket_comm):
    """Test registro de handlers de mensajes"""
    
    async def test_handler(message):
        pass
    
    # Registrar handler
    socket_comm.register_message_handler(MessageType.COMMAND, test_handler)
    assert MessageType.COMMAND in socket_comm.message_handlers
    
    # Desregistrar handler
    socket_comm.unregister_message_handler(MessageType.COMMAND)
    assert MessageType.COMMAND not in socket_comm.message_handlers

@pytest.mark.asyncio
async def test_handle_received_message(socket_comm):
    """Test manejo de mensajes recibidos"""
    
    message_str = json.dumps({
        'type': 'command',
        'data': {'action': 'test'},
        'timestamp': 123456789.0,
        'id': 'test-id'
    })
    
    await socket_comm._handle_received_message(message_str)
    
    # Verificar que el mensaje se agregó a la cola de entrada
    assert socket_comm.incoming_queue.qsize() == 1
    
    message = await socket_comm.incoming_queue.get()
    assert message.type == MessageType.COMMAND
    assert message.data == {'action': 'test'}
    assert message.id == 'test-id'

@pytest.mark.asyncio
async def test_invalid_message_handling(socket_comm):
    """Test manejo de mensajes inválidos"""
    
    # Mensaje JSON inválido
    invalid_message = "invalid json {"
    
    # No debería lanzar excepción
    await socket_comm._handle_received_message(invalid_message)
    
    # La cola debería estar vacía
    assert socket_comm.incoming_queue.qsize() == 0

def test_is_connected(socket_comm):
    """Test verificación de conexión"""
    
    assert socket_comm.is_connected() is False
    
    socket_comm.connected = True
    assert socket_comm.is_connected() is True

def test_get_connection_info(socket_comm):
    """Test obtener información de conexión"""
    
    info = socket_comm.get_connection_info()
    
    assert 'connected' in info
    assert 'host' in info
    assert 'port' in info
    assert 'client_address' in info
    assert 'initialized' in info
    assert 'running' in info
    
    assert info['connected'] is False
    assert info['host'] == 'localhost'
    assert info['port'] == 12347

@pytest.mark.asyncio
async def test_shutdown(socket_comm):
    """Test cierre limpio"""
    
    # Simular que está corriendo
    socket_comm.running = True
    socket_comm.initialized = True
    
    await socket_comm.shutdown()
    
    assert socket_comm.running is False
    assert socket_comm.connected is False
    assert socket_comm.initialized is False
