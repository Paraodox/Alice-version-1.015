
"""
Computer Interface - Interacción con interfaces de computadora
Maneja la automatización de GUI, control de mouse, teclado y ventanas
"""

import time
import asyncio
import subprocess
import os
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

# Intentar importar librerías de automatización
try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False

try:
    import pygetwindow as gw
    PYGETWINDOW_AVAILABLE = True
except ImportError:
    PYGETWINDOW_AVAILABLE = False

try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except ImportError:
    KEYBOARD_AVAILABLE = False

try:
    import mouse
    MOUSE_AVAILABLE = True
except ImportError:
    MOUSE_AVAILABLE = False

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

from utils.logger import get_logger

class ActionType(Enum):
    """Tipos de acciones de interfaz"""
    CLICK = "click"
    DOUBLE_CLICK = "double_click"
    RIGHT_CLICK = "right_click"
    DRAG = "drag"
    TYPE = "type"
    KEY_PRESS = "key_press"
    SCROLL = "scroll"
    SCREENSHOT = "screenshot"
    WINDOW_CONTROL = "window_control"

@dataclass
class InterfaceAction:
    """Estructura para acciones de interfaz"""
    action_type: ActionType
    coordinates: Optional[Tuple[int, int]] = None
    text: Optional[str] = None
    key: Optional[str] = None
    window_title: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None

class ComputerInterface:
    """Interfaz para control de computadora"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = get_logger(__name__)
        
        # Configuraciones
        self.screenshot_interval = config.get('screenshot_interval', 0.5)
        self.click_delay = config.get('click_delay', 0.1)
        self.type_delay = config.get('type_delay', 0.05)
        self.safe_mode = config.get('safe_mode', True)
        
        # Estado
        self.last_screenshot = None
        self.active_windows = []
        self.screen_regions = {}
        self.screen_width = 1920
        self.screen_height = 1080
        
        # Estado de inicialización
        self.initialized = False
        
        # Configurar pyautogui si está disponible
        if PYAUTOGUI_AVAILABLE:
            pyautogui.FAILSAFE = self.safe_mode
            pyautogui.PAUSE = self.click_delay
    
    async def initialize(self):
        """Inicializa la interfaz de computadora"""
        self.logger.info("Inicializando interfaz de computadora...")
        
        try:
            # Verificar que las librerías estén disponibles
            self._check_dependencies()
            
            # Obtener información de pantalla
            await self._get_screen_info()
            
            # Configurar regiones de interés
            await self._setup_screen_regions()
            
            self.initialized = True
            self.logger.info("Interfaz de computadora inicializada correctamente")
            
        except Exception as e:
            self.logger.error(f"Error inicializando interfaz: {e}")
            # No hacer raise para que Alice pueda funcionar sin todas las librerías
            self.logger.warning("Interfaz de computadora funcionará con capacidades limitadas")
    
    async def execute_command(self, intent: Dict[str, Any], command) -> bool:
        """Ejecuta un comando de interfaz"""
        if not self.initialized:
            await self.initialize()
            
        action_type = intent.get('action', 'unknown')
        entities = intent.get('entities', {})
        
        self.logger.info(f"Ejecutando acción de interfaz: {action_type}")
        
        try:
            if action_type == 'click':
                return await self._execute_click(entities)
            elif action_type == 'type':
                return await self._execute_type(entities)
            elif action_type == 'open_application':
                return await self._execute_open_app(entities)
            elif action_type == 'close_application':
                return await self._execute_close_app(entities)
            elif action_type == 'screenshot':
                return await self._execute_screenshot(entities)
            elif action_type == 'key_press':
                return await self._execute_key_press(entities)
            elif action_type == 'window_control':
                return await self._execute_window_control(entities)
            else:
                self.logger.warning(f"Acción desconocida: {action_type}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error ejecutando comando de interfaz: {e}")
            return False
    
    async def _execute_click(self, entities: Dict[str, Any]) -> bool:
        """Ejecuta un clic en coordenadas específicas"""
        coordinates = entities.get('coordinates')
        if not coordinates or len(coordinates) != 2:
            self.logger.error("Coordenadas inválidas para clic")
            return False
        
        try:
            x, y = coordinates
            self.logger.debug(f"Haciendo clic en ({x}, {y})")
            
            if PYAUTOGUI_AVAILABLE:
                # Verificar que las coordenadas estén en pantalla
                if 0 <= x <= self.screen_width and 0 <= y <= self.screen_height:
                    pyautogui.click(x, y)
                    await asyncio.sleep(self.click_delay)
                    return True
                else:
                    self.logger.error(f"Coordenadas fuera de pantalla: ({x}, {y})")
                    return False
            elif MOUSE_AVAILABLE:
                # Usar mouse como alternativa
                mouse.move(x, y)
                mouse.click('left')
                await asyncio.sleep(self.click_delay)
                return True
            else:
                # Usar xdotool en Linux como último recurso
                result = subprocess.run(['xdotool', 'mousemove', str(x), str(y), 'click', '1'], 
                                      capture_output=True, text=True)
                return result.returncode == 0
                
        except Exception as e:
            self.logger.error(f"Error ejecutando clic: {e}")
            return False
    
    async def _execute_type(self, entities: Dict[str, Any]) -> bool:
        """Ejecuta escritura de texto"""
        text = entities.get('text_to_type')
        if not text:
            self.logger.error("No hay texto para escribir")
            return False
        
        try:
            self.logger.debug(f"Escribiendo texto: {text}")
            
            if PYAUTOGUI_AVAILABLE:
                pyautogui.typewrite(text, interval=self.type_delay)
                return True
            elif KEYBOARD_AVAILABLE:
                keyboard.write(text)
                return True
            else:
                # Usar xdotool en Linux
                result = subprocess.run(['xdotool', 'type', text], 
                                      capture_output=True, text=True)
                return result.returncode == 0
                
        except Exception as e:
            self.logger.error(f"Error escribiendo texto: {e}")
            return False
    
    async def _execute_key_press(self, entities: Dict[str, Any]) -> bool:
        """Ejecuta presión de tecla especial"""
        key = entities.get('key')
        if not key:
            self.logger.error("No se especificó tecla")
            return False
        
        try:
            self.logger.debug(f"Presionando tecla: {key}")
            
            if PYAUTOGUI_AVAILABLE:
                pyautogui.press(key)
                return True
            elif KEYBOARD_AVAILABLE:
                keyboard.press_and_release(key)
                return True
            else:
                # Usar xdotool en Linux
                result = subprocess.run(['xdotool', 'key', key], 
                                      capture_output=True, text=True)
                return result.returncode == 0
                
        except Exception as e:
            self.logger.error(f"Error presionando tecla: {e}")
            return False
    
    async def _execute_open_app(self, entities: Dict[str, Any]) -> bool:
        """Abre una aplicación"""
        app_name = entities.get('application')
        if not app_name:
            self.logger.error("No se especificó aplicación")
            return False
        
        try:
            self.logger.debug(f"Abriendo aplicación: {app_name}")
            
            # Mapeo de nombres comunes a ejecutables
            app_mapping = {
                'notepad': 'notepad.exe',
                'calculator': 'calc.exe',
                'chrome': 'chrome.exe',
                'firefox': 'firefox.exe',
                'explorer': 'explorer.exe',
                'cmd': 'cmd.exe',
                'terminal': 'gnome-terminal',
                'gedit': 'gedit'
            }
            
            executable = app_mapping.get(app_name.lower(), app_name)
            
            # Intentar abrir usando subprocess
            if os.name == 'nt':  # Windows
                subprocess.Popen(executable, shell=True)
            else:  # Linux/Unix
                subprocess.Popen(executable, shell=True)
            
            await asyncio.sleep(1)  # Dar tiempo para que se abra
            return True
                
        except Exception as e:
            self.logger.error(f"Error abriendo aplicación: {e}")
            return False
    
    async def _execute_close_app(self, entities: Dict[str, Any]) -> bool:
        """Cierra una aplicación"""
        app_name = entities.get('application')
        if not app_name:
            self.logger.error("No se especificó aplicación")
            return False
        
        try:
            self.logger.debug(f"Cerrando aplicación: {app_name}")
            
            # Buscar ventana por nombre
            if PYGETWINDOW_AVAILABLE:
                windows = gw.getWindowsWithTitle(app_name)
                if windows:
                    windows[0].close()
                    return True
                else:
                    # Buscar por título parcial
                    all_windows = gw.getAllWindows()
                    for window in all_windows:
                        if app_name.lower() in window.title.lower():
                            window.close()
                            return True
                    
                    self.logger.warning(f"No se encontró ventana: {app_name}")
                    return False
            else:
                # Usar Alt+F4 como alternativa
                if PYAUTOGUI_AVAILABLE:
                    pyautogui.hotkey('alt', 'f4')
                    return True
                else:
                    result = subprocess.run(['xdotool', 'key', 'alt+F4'], 
                                          capture_output=True, text=True)
                    return result.returncode == 0
                
        except Exception as e:
            self.logger.error(f"Error cerrando aplicación: {e}")
            return False
    
    async def _execute_screenshot(self, entities: Dict[str, Any]) -> bool:
        """Toma una captura de pantalla"""
        try:
            self.logger.debug("Tomando captura de pantalla")
            
            # Crear directorio data si no existe
            data_dir = Path("data")
            data_dir.mkdir(exist_ok=True)
            
            timestamp = int(time.time())
            filename = f"screenshot_{timestamp}.png"
            filepath = data_dir / filename
            
            if PYAUTOGUI_AVAILABLE:
                screenshot = pyautogui.screenshot()
                screenshot.save(str(filepath))
                self.last_screenshot = screenshot
            else:
                # Usar scrot en Linux
                result = subprocess.run(['scrot', str(filepath)], 
                                      capture_output=True, text=True)
                if result.returncode != 0:
                    # Intentar con gnome-screenshot
                    result = subprocess.run(['gnome-screenshot', '-f', str(filepath)], 
                                          capture_output=True, text=True)
                    if result.returncode != 0:
                        return False
            
            self.logger.info(f"Captura guardada: {filename}")
            return True
                
        except Exception as e:
            self.logger.error(f"Error tomando captura: {e}")
            return False
    
    async def _execute_window_control(self, entities: Dict[str, Any]) -> bool:
        """Controla ventanas (minimizar, maximizar, etc.)"""
        try:
            # TODO: Implementar control de ventanas más específico
            self.logger.info("Control de ventanas ejecutado")
            return True
        except Exception as e:
            self.logger.error(f"Error en control de ventanas: {e}")
            return False
    
    async def get_active_windows(self) -> List[Dict[str, Any]]:
        """Obtiene lista de ventanas activas"""
        windows = []
        
        try:
            if PYGETWINDOW_AVAILABLE:
                for window in gw.getAllWindows():
                    if window.title and window.visible:
                        windows.append({
                            'title': window.title,
                            'left': window.left,
                            'top': window.top,
                            'width': window.width,
                            'height': window.height,
                            'active': window.isActive
                        })
            else:
                # Usar wmctrl en Linux como alternativa
                try:
                    result = subprocess.run(['wmctrl', '-l'], capture_output=True, text=True)
                    if result.returncode == 0:
                        for line in result.stdout.strip().split('\n'):
                            if line:
                                parts = line.split(None, 3)
                                if len(parts) >= 4:
                                    windows.append({
                                        'title': parts[3],
                                        'id': parts[0],
                                        'desktop': parts[1],
                                        'host': parts[2]
                                    })
                except:
                    pass
                    
        except Exception as e:
            self.logger.error(f"Error obteniendo ventanas: {e}")
        
        return windows
    
    async def find_image_on_screen(self, image_path: str, confidence: float = 0.8) -> Optional[Tuple[int, int]]:
        """Busca una imagen en la pantalla"""
        try:
            if PYAUTOGUI_AVAILABLE:
                location = pyautogui.locateOnScreen(image_path, confidence=confidence)
                if location:
                    center = pyautogui.center(location)
                    return (center.x, center.y)
        except Exception as e:
            self.logger.error(f"Error buscando imagen: {e}")
        
        return None
    
    async def get_pixel_color(self, x: int, y: int) -> Tuple[int, int, int]:
        """Obtiene el color de un pixel específico"""
        try:
            if PYAUTOGUI_AVAILABLE:
                return pyautogui.pixel(x, y)
        except Exception as e:
            self.logger.error(f"Error obteniendo color de pixel: {e}")
        
        return (0, 0, 0)
    
    async def wait_for_image(self, image_path: str, timeout: int = 10) -> bool:
        """Espera hasta que aparezca una imagen en pantalla"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            location = await self.find_image_on_screen(image_path)
            if location:
                return True
            await asyncio.sleep(0.5)
        
        return False
    
    def _check_dependencies(self):
        """Verifica que las dependencias estén disponibles"""
        available_modules = []
        missing_modules = []
        
        modules = [
            ('pyautogui', PYAUTOGUI_AVAILABLE),
            ('pygetwindow', PYGETWINDOW_AVAILABLE),
            ('keyboard', KEYBOARD_AVAILABLE),
            ('mouse', MOUSE_AVAILABLE),
            ('PIL', PIL_AVAILABLE)
        ]
        
        for module_name, available in modules:
            if available:
                available_modules.append(module_name)
            else:
                missing_modules.append(module_name)
        
        self.logger.info(f"Módulos disponibles: {available_modules}")
        if missing_modules:
            self.logger.warning(f"Módulos faltantes: {missing_modules}")
    
    async def _get_screen_info(self):
        """Obtiene información de la pantalla"""
        try:
            if PYAUTOGUI_AVAILABLE:
                screen_size = pyautogui.size()
                self.screen_width = screen_size.width
                self.screen_height = screen_size.height
            else:
                # Usar xrandr en Linux
                try:
                    result = subprocess.run(['xrandr'], capture_output=True, text=True)
                    if result.returncode == 0:
                        for line in result.stdout.split('\n'):
                            if ' connected primary ' in line or ' connected ' in line:
                                parts = line.split()
                                for part in parts:
                                    if 'x' in part and '+' in part:
                                        resolution = part.split('+')[0]
                                        if 'x' in resolution:
                                            width, height = resolution.split('x')
                                            self.screen_width = int(width)
                                            self.screen_height = int(height)
                                            break
                                break
                except:
                    # Valores por defecto
                    self.screen_width = 1920
                    self.screen_height = 1080
                    
            self.logger.info(f"Resolución de pantalla: {self.screen_width}x{self.screen_height}")
            
        except Exception as e:
            self.logger.error(f"Error obteniendo info de pantalla: {e}")
            # Usar valores por defecto
            self.screen_width = 1920
            self.screen_height = 1080
    
    async def _setup_screen_regions(self):
        """Configura regiones de interés en la pantalla"""
        # Definir regiones comunes
        self.screen_regions = {
            'full_screen': (0, 0, self.screen_width, self.screen_height),
            'top_half': (0, 0, self.screen_width, self.screen_height // 2),
            'bottom_half': (0, self.screen_height // 2, self.screen_width, self.screen_height),
            'left_half': (0, 0, self.screen_width // 2, self.screen_height),
            'right_half': (self.screen_width // 2, 0, self.screen_width, self.screen_height),
            'center': (self.screen_width // 4, self.screen_height // 4, 
                      3 * self.screen_width // 4, 3 * self.screen_height // 4),
            'top_left': (0, 0, self.screen_width // 2, self.screen_height // 2),
            'top_right': (self.screen_width // 2, 0, self.screen_width, self.screen_height // 2),
            'bottom_left': (0, self.screen_height // 2, self.screen_width // 2, self.screen_height),
            'bottom_right': (self.screen_width // 2, self.screen_height // 2, self.screen_width, self.screen_height)
        }
        
        self.logger.debug(f"Configuradas {len(self.screen_regions)} regiones de pantalla")
    
    def get_capabilities(self) -> Dict[str, bool]:
        """Retorna las capacidades disponibles"""
        return {
            'click': PYAUTOGUI_AVAILABLE or MOUSE_AVAILABLE,
            'type': PYAUTOGUI_AVAILABLE or KEYBOARD_AVAILABLE,
            'screenshot': PYAUTOGUI_AVAILABLE,
            'window_control': PYGETWINDOW_AVAILABLE,
            'image_recognition': PYAUTOGUI_AVAILABLE and PIL_AVAILABLE,
            'key_press': PYAUTOGUI_AVAILABLE or KEYBOARD_AVAILABLE
        }
    
    async def shutdown(self):
        """Cierra la interfaz de computadora"""
        self.logger.info("Cerrando interfaz de computadora...")
        # Limpiar recursos si es necesario
        self.initialized = False
        self.logger.info("Interfaz de computadora cerrada")
