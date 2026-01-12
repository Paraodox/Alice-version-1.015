
"""
Socket Communication - Comunicación con Unity
Maneja la comunicación bidireccional entre Python y Unity
"""

import asyncio
import json
import socket
import time
from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum

from utils.logger import get_logger

class MessageType(Enum):
    """Tipos de mensajes entre Python y Unity"""
    STATE_UPDATE = "state_update"
    COMMAND = "command"
    RESPONSE = "response"
    ANIMATION = "animation"
    EXPRESSION = "expression"
    VOICE = "voice"
    ERROR = "error"
    HEARTBEAT = "heartbeat"

@dataclass
class SocketMessage:
    """Estructura para mensajes de socket"""
    type: MessageType
    data: Dict[str, Any]
    timestamp: float
    id: Optional[str] = None

class SocketCommunication:
    """Comunicación por sockets con Unity"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = get_logger(__name__)
        
        # Configuraciones de socket
        self.host = config.get('host', 'localhost')
        self.port = config.get('port', 12345)
        self.buffer_size = config.get('buffer_size', 4096)
        self.heartbeat_interval = config.get('heartbeat_interval', 5.0)
        
        # Estado de conexión
        self.server_socket = None
        self.client_socket = None
        self.connected = False
        self.running = False
        
        # Callbacks para mensajes
        self.message_handlers = {}
        
        # Cola de mensajes
        self.outgoing_queue = asyncio.Queue()
        self.incoming_queue = asyncio.Queue()
        
        # Tareas asíncronas
        self.server_task = None
        self.heartbeat_task = None
        self.message_processor_task = None
        
        # Estado de inicialización
        self.initialized = False
    
    async def initialize(self):
        """Inicializa la comunicación por sockets"""
        self.logger.info("Inicializando comunicación por sockets...")
        
        try:
            # Iniciar servidor
            await self._start_server()
            
            # Iniciar tareas asíncronas
            await self._start_async_tasks()
            
            self.initialized = True
            self.logger.info(f"Servidor socket iniciado en {self.host}:{self.port}")
            
        except Exception as e:
            self.logger.error(f"Error inicializando sockets: {e}")
            # No hacer raise para que Alice pueda funcionar sin Unity
            self.logger.warning("Alice funcionará sin conexión a Unity")
    
    async def _start_server(self):
        """Inicia el servidor de sockets"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(1)
            self.server_socket.setblocking(False)
            
            self.running = True
            
            # Iniciar tarea de aceptar conexiones
            self.server_task = asyncio.create_task(self._accept_connections())
            
        except Exception as e:
            self.logger.error(f"Error iniciando servidor: {e}")
            raise
    
    async def _start_async_tasks(self):
        """Inicia las tareas asíncronas"""
        # Tarea de heartbeat
        self.heartbeat_task = asyncio.create_task(self._heartbeat_loop())
        
        # Tarea de procesamiento de mensajes
        self.message_processor_task = asyncio.create_task(self._process_messages())
    
    async def _accept_connections(self):
        """Acepta conexiones entrantes"""
        self.logger.info("Esperando conexiones de Unity...")
        
        while self.running:
            try:
                # Esperar conexión con timeout
                try:
                    client_socket, address = await asyncio.wait_for(
                        asyncio.get_event_loop().sock_accept(self.server_socket),
                        timeout=1.0
                    )
                    
                    self.logger.info(f"Unity conectado desde {address}")
                    
                    # Configurar cliente
                    self.client_socket = client_socket
                    self.connected = True
                    
                    # Iniciar tarea de recepción
                    asyncio.create_task(self._receive_messages())
                    
                except asyncio.TimeoutError:
                    # Timeout normal, continuar
                    continue
                    
            except asyncio.CancelledError:
                break
            except Exception as e:
                if self.running:
                    self.logger.error(f"Error aceptando conexión: {e}")
                await asyncio.sleep(1)
    
    async def _receive_messages(self):
        """Recibe mensajes del cliente"""
        while self.connected and self.running:
            try:
                # Recibir datos con timeout
                try:
                    data = await asyncio.wait_for(
                        asyncio.get_event_loop().sock_recv(self.client_socket, self.buffer_size),
                        timeout=1.0
                    )
                except asyncio.TimeoutError:
                    continue
                
                if not data:
                    self.logger.warning("Conexión cerrada por Unity")
                    self.connected = False
                    break
                
                # Decodificar mensaje
                message_str = data.decode('utf-8')
                
                # Puede haber múltiples mensajes en un paquete
                messages = message_str.strip().split('\n')
                
                for msg_str in messages:
                    if msg_str:
                        await self._handle_received_message(msg_str)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error recibiendo mensaje: {e}")
                self.connected = False
                break
        
        # Limpiar conexión
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass
            self.client_socket = None
    
    async def _handle_received_message(self, message_str: str):
        """Maneja un mensaje recibido"""
        try:
            # Parsear JSON
            message_data = json.loads(message_str)
            
            # Crear objeto mensaje
            message = SocketMessage(
                type=MessageType(message_data.get('type', 'unknown')),
                data=message_data.get('data', {}),
                timestamp=message_data.get('timestamp', time.time()),
                id=message_data.get('id')
            )
            
            # Agregar a cola de entrada
            await self.incoming_queue.put(message)
            
            self.logger.debug(f"Mensaje recibido: {message.type.value}")
            
        except Exception as e:
            self.logger.error(f"Error procesando mensaje recibido: {e}")
    
    async def _process_messages(self):
        """Procesa mensajes de las colas"""
        while self.running:
            try:
                # Procesar mensajes entrantes
                try:
                    message = await asyncio.wait_for(self.incoming_queue.get(), timeout=0.1)
                    await self._dispatch_message(message)
                except asyncio.TimeoutError:
                    pass
                
                # Procesar mensajes salientes
                try:
                    message = await asyncio.wait_for(self.outgoing_queue.get(), timeout=0.1)
                    await self._send_message_to_unity(message)
                except asyncio.TimeoutError:
                    pass
                
            except Exception as e:
                self.logger.error(f"Error procesando mensajes: {e}")
                await asyncio.sleep(0.1)
    
    async def _dispatch_message(self, message: SocketMessage):
        """Despacha un mensaje a su handler correspondiente"""
        try:
            handler = self.message_handlers.get(message.type)
            if handler:
                await handler(message)
            else:
                self.logger.debug(f"No hay handler para mensaje tipo: {message.type.value}")
                
        except Exception as e:
            self.logger.error(f"Error despachando mensaje: {e}")
    
    async def _send_message_to_unity(self, message: SocketMessage):
        """Envía un mensaje a Unity"""
        if not self.connected or not self.client_socket:
            self.logger.debug("No hay conexión con Unity, mensaje descartado")
            return
        
        try:
            # Convertir mensaje a JSON
            message_dict = {
                'type': message.type.value,
                'data': message.data,
                'timestamp': message.timestamp,
                'id': message.id
            }
            
            message_str = json.dumps(message_dict) + '\n'
            message_bytes = message_str.encode('utf-8')
            
            # Enviar
            await asyncio.get_event_loop().sock_sendall(self.client_socket, message_bytes)
            
            self.logger.debug(f"Mensaje enviado: {message.type.value}")
            
        except Exception as e:
            self.logger.error(f"Error enviando mensaje: {e}")
            self.connected = False
    
    async def _heartbeat_loop(self):
        """Bucle de heartbeat para mantener la conexión"""
        while self.running:
            try:
                if self.connected:
                    await self.send_heartbeat()
                
                await asyncio.sleep(self.heartbeat_interval)
                
            except Exception as e:
                self.logger.error(f"Error en heartbeat: {e}")
                await asyncio.sleep(1)
    
    # Métodos públicos para enviar mensajes específicos
    
    async def send_state_update(self, state_data: Dict[str, Any]):
        """Envía actualización de estado a Unity"""
        message = SocketMessage(
            type=MessageType.STATE_UPDATE,
            data=state_data,
            timestamp=time.time()
        )
        
        await self.outgoing_queue.put(message)
    
    async def send_animation_command(self, animation_name: str, parameters: Dict[str, Any] = None):
        """Envía comando de animación a Unity"""
        if parameters is None:
            parameters = {}
        
        message = SocketMessage(
            type=MessageType.ANIMATION,
            data={
                'animation': animation_name,
                'parameters': parameters
            },
            timestamp=time.time()
        )
        
        await self.outgoing_queue.put(message)
    
    async def send_expression_command(self, expression_name: str, intensity: float = 1.0):
        """Envía comando de expresión facial a Unity"""
        message = SocketMessage(
            type=MessageType.EXPRESSION,
            data={
                'expression': expression_name,
                'intensity': intensity
            },
            timestamp=time.time()
        )
        
        await self.outgoing_queue.put(message)
    
    async def send_voice_command(self, text: str, voice_settings: Dict[str, Any] = None):
        """Envía comando de voz a Unity"""
        if voice_settings is None:
            voice_settings = {}
        
        message = SocketMessage(
            type=MessageType.VOICE,
            data={
                'text': text,
                'settings': voice_settings
            },
            timestamp=time.time()
        )
        
        await self.outgoing_queue.put(message)
    
    async def send_heartbeat(self):
        """Envía heartbeat a Unity"""
        message = SocketMessage(
            type=MessageType.HEARTBEAT,
            data={'status': 'alive', 'timestamp': time.time()},
            timestamp=time.time()
        )
        
        await self.outgoing_queue.put(message)
    
    # Métodos para registrar handlers
    
    def register_message_handler(self, message_type: MessageType, handler: Callable):
        """Registra un handler para un tipo de mensaje"""
        self.message_handlers[message_type] = handler
        self.logger.debug(f"Handler registrado para: {message_type.value}")
    
    def unregister_message_handler(self, message_type: MessageType):
        """Desregistra un handler"""
        if message_type in self.message_handlers:
            del self.message_handlers[message_type]
            self.logger.debug(f"Handler desregistrado para: {message_type.value}")
    
    # Métodos de estado
    
    def is_connected(self) -> bool:
        """Verifica si Unity está conectado"""
        return self.connected
    
    def get_connection_info(self) -> Dict[str, Any]:
        """Obtiene información de la conexión"""
        client_address = None
        if self.client_socket:
            try:
                client_address = self.client_socket.getpeername()
            except:
                pass
                
        return {
            'connected': self.connected,
            'host': self.host,
            'port': self.port,
            'client_address': client_address,
            'initialized': self.initialized,
            'running': self.running
        }
    
    async def shutdown(self):
        """Cierra la comunicación por sockets"""
        self.logger.info("Cerrando comunicación por sockets...")
        
        # Detener bucles
        self.running = False
        
        # Cancelar tareas
        tasks_to_cancel = [self.server_task, self.heartbeat_task, self.message_processor_task]
        for task in tasks_to_cancel:
            if task and not task.done():
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
        
        # Cerrar conexiones
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        
        self.connected = False
        self.initialized = False
        
        self.logger.info("Comunicación por sockets cerrada")
    
    async def close(self):
        """Alias para shutdown para compatibilidad"""
        await self.shutdown()
