
"""
System Integrations - Integraciones con aplicaciones del sistema para Alice v0.1
Proporciona acceso a calendario, archivos, aplicaciones y navegador web
"""

import os
import json
import subprocess
import webbrowser
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import sqlite3
import shutil
import mimetypes

from utils.logger import get_logger

class SystemIntegrations:
    """Gestor de integraciones con el sistema operativo y aplicaciones"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = get_logger(__name__)
        
        # Configuraciones
        self.safe_mode = config.get('safe_mode', True)
        self.allowed_directories = config.get('allowed_directories', [
            str(Path.home()),
            '/tmp',
            '/var/tmp'
        ])
        self.blocked_extensions = config.get('blocked_extensions', [
            '.exe', '.bat', '.cmd', '.sh', '.ps1'
        ])
        
        # Estado
        self.initialized = False
        self.calendar_db_path = Path("data/alice_calendar.db")
        self.bookmarks_path = Path("data/web_bookmarks.json")
    
    async def initialize(self):
        """Inicializa las integraciones del sistema"""
        self.logger.info("Inicializando integraciones del sistema...")
        
        try:
            # Crear directorio de datos
            Path("data").mkdir(exist_ok=True)
            
            # Inicializar base de datos de calendario
            await self._init_calendar_db()
            
            # Cargar marcadores web
            await self._load_web_bookmarks()
            
            self.initialized = True
            self.logger.info("Integraciones del sistema inicializadas")
            
        except Exception as e:
            self.logger.error(f"Error inicializando integraciones: {e}")
            raise
    
    # === GESTIÓN DE CALENDARIO ===
    
    async def _init_calendar_db(self):
        """Inicializa la base de datos del calendario"""
        conn = sqlite3.connect(self.calendar_db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                start_time TEXT NOT NULL,
                end_time TEXT,
                location TEXT,
                category TEXT,
                priority INTEGER DEFAULT 1,
                reminder_minutes INTEGER DEFAULT 15,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id INTEGER,
                reminder_time TEXT NOT NULL,
                message TEXT,
                sent BOOLEAN DEFAULT FALSE,
                FOREIGN KEY (event_id) REFERENCES events (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    async def create_calendar_event(self, title: str, start_time: str, 
                                  end_time: str = None, description: str = None,
                                  location: str = None, category: str = "general",
                                  priority: int = 1, reminder_minutes: int = 15) -> int:
        """Crea un evento en el calendario"""
        
        try:
            # Validar formato de tiempo
            start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            end_dt = None
            if end_time:
                end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
            
            conn = sqlite3.connect(self.calendar_db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO events (title, description, start_time, end_time, location, category, priority, reminder_minutes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (title, description, start_time, end_time, location, category, priority, reminder_minutes))
            
            event_id = cursor.lastrowid
            
            # Crear recordatorio si se especifica
            if reminder_minutes > 0:
                reminder_time = start_dt - timedelta(minutes=reminder_minutes)
                cursor.execute('''
                    INSERT INTO reminders (event_id, reminder_time, message)
                    VALUES (?, ?, ?)
                ''', (event_id, reminder_time.isoformat(), f"Recordatorio: {title}"))
            
            conn.commit()
            conn.close()
            
            self.logger.info(f"Evento creado: {title} (ID: {event_id})")
            return event_id
            
        except Exception as e:
            self.logger.error(f"Error creando evento: {e}")
            raise
    
    async def get_calendar_events(self, start_date: str = None, end_date: str = None,
                                category: str = None, limit: int = 50) -> List[Dict[str, Any]]:
        """Obtiene eventos del calendario"""
        
        conn = sqlite3.connect(self.calendar_db_path)
        cursor = conn.cursor()
        
        sql = "SELECT * FROM events WHERE 1=1"
        params = []
        
        if start_date:
            sql += " AND start_time >= ?"
            params.append(start_date)
        
        if end_date:
            sql += " AND start_time <= ?"
            params.append(end_date)
        
        if category:
            sql += " AND category = ?"
            params.append(category)
        
        sql += " ORDER BY start_time ASC LIMIT ?"
        params.append(limit)
        
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        conn.close()
        
        events = []
        for row in rows:
            events.append({
                'id': row[0],
                'title': row[1],
                'description': row[2],
                'start_time': row[3],
                'end_time': row[4],
                'location': row[5],
                'category': row[6],
                'priority': row[7],
                'reminder_minutes': row[8],
                'created_at': row[9],
                'updated_at': row[10]
            })
        
        return events
    
    async def get_upcoming_events(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Obtiene eventos próximos"""
        now = datetime.now()
        end_time = now + timedelta(hours=hours)
        
        return await self.get_calendar_events(
            start_date=now.isoformat(),
            end_date=end_time.isoformat()
        )
    
    async def delete_calendar_event(self, event_id: int) -> bool:
        """Elimina un evento del calendario"""
        try:
            conn = sqlite3.connect(self.calendar_db_path)
            cursor = conn.cursor()
            
            # Eliminar recordatorios asociados
            cursor.execute("DELETE FROM reminders WHERE event_id = ?", (event_id,))
            
            # Eliminar evento
            cursor.execute("DELETE FROM events WHERE id = ?", (event_id,))
            
            deleted = cursor.rowcount > 0
            conn.commit()
            conn.close()
            
            if deleted:
                self.logger.info(f"Evento eliminado: {event_id}")
            
            return deleted
            
        except Exception as e:
            self.logger.error(f"Error eliminando evento: {e}")
            return False
    
    # === GESTIÓN DE ARCHIVOS ===
    
    async def list_files(self, directory: str, pattern: str = "*", 
                        include_hidden: bool = False) -> List[Dict[str, Any]]:
        """Lista archivos en un directorio"""
        
        if not await self._is_safe_path(directory):
            raise PermissionError(f"Acceso denegado al directorio: {directory}")
        
        try:
            path = Path(directory)
            if not path.exists():
                return []
            
            files = []
            for item in path.iterdir():
                if not include_hidden and item.name.startswith('.'):
                    continue
                
                # Aplicar patrón si se especifica
                if pattern != "*" and not item.match(pattern):
                    continue
                
                file_info = {
                    'name': item.name,
                    'path': str(item),
                    'is_directory': item.is_dir(),
                    'size': item.stat().st_size if item.is_file() else 0,
                    'modified': datetime.fromtimestamp(item.stat().st_mtime).isoformat(),
                    'extension': item.suffix if item.is_file() else None,
                    'mime_type': mimetypes.guess_type(str(item))[0] if item.is_file() else None
                }
                
                files.append(file_info)
            
            # Ordenar por nombre
            files.sort(key=lambda x: (not x['is_directory'], x['name'].lower()))
            
            return files
            
        except Exception as e:
            self.logger.error(f"Error listando archivos en {directory}: {e}")
            raise
    
    async def read_file_content(self, file_path: str, encoding: str = 'utf-8') -> str:
        """Lee el contenido de un archivo"""
        
        if not await self._is_safe_path(file_path):
            raise PermissionError(f"Acceso denegado al archivo: {file_path}")
        
        try:
            path = Path(file_path)
            if not path.exists() or not path.is_file():
                raise FileNotFoundError(f"Archivo no encontrado: {file_path}")
            
            # Verificar extensión
            if path.suffix.lower() in self.blocked_extensions:
                raise PermissionError(f"Tipo de archivo no permitido: {path.suffix}")
            
            with open(path, 'r', encoding=encoding) as f:
                content = f.read()
            
            self.logger.debug(f"Archivo leído: {file_path}")
            return content
            
        except Exception as e:
            self.logger.error(f"Error leyendo archivo {file_path}: {e}")
            raise
    
    async def write_file_content(self, file_path: str, content: str, 
                               encoding: str = 'utf-8', backup: bool = True) -> bool:
        """Escribe contenido a un archivo"""
        
        if not await self._is_safe_path(file_path):
            raise PermissionError(f"Acceso denegado al archivo: {file_path}")
        
        try:
            path = Path(file_path)
            
            # Verificar extensión
            if path.suffix.lower() in self.blocked_extensions:
                raise PermissionError(f"Tipo de archivo no permitido: {path.suffix}")
            
            # Crear backup si el archivo existe
            if backup and path.exists():
                backup_path = path.with_suffix(path.suffix + '.backup')
                shutil.copy2(path, backup_path)
            
            # Crear directorio padre si no existe
            path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(path, 'w', encoding=encoding) as f:
                f.write(content)
            
            self.logger.info(f"Archivo escrito: {file_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error escribiendo archivo {file_path}: {e}")
            return False
    
    async def copy_file(self, source: str, destination: str) -> bool:
        """Copia un archivo"""
        
        if not await self._is_safe_path(source) or not await self._is_safe_path(destination):
            raise PermissionError("Acceso denegado a uno de los archivos")
        
        try:
            source_path = Path(source)
            dest_path = Path(destination)
            
            if not source_path.exists():
                raise FileNotFoundError(f"Archivo fuente no encontrado: {source}")
            
            # Crear directorio destino si no existe
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            
            shutil.copy2(source_path, dest_path)
            
            self.logger.info(f"Archivo copiado: {source} -> {destination}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error copiando archivo: {e}")
            return False
    
    async def delete_file(self, file_path: str, confirm: bool = False) -> bool:
        """Elimina un archivo"""
        
        if not confirm and self.safe_mode:
            raise PermissionError("Eliminación requiere confirmación en modo seguro")
        
        if not await self._is_safe_path(file_path):
            raise PermissionError(f"Acceso denegado al archivo: {file_path}")
        
        try:
            path = Path(file_path)
            
            if not path.exists():
                return False
            
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                shutil.rmtree(path)
            
            self.logger.info(f"Archivo eliminado: {file_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error eliminando archivo: {e}")
            return False
    
    # === CONTROL DE APLICACIONES ===
    
    async def launch_application(self, app_name: str, args: List[str] = None) -> bool:
        """Lanza una aplicación"""
        
        if self.safe_mode:
            # Lista de aplicaciones permitidas en modo seguro
            safe_apps = [
                'notepad', 'gedit', 'nano', 'vim',
                'firefox', 'chrome', 'chromium',
                'calculator', 'calc',
                'file-manager', 'nautilus', 'dolphin'
            ]
            
            if app_name.lower() not in safe_apps:
                raise PermissionError(f"Aplicación no permitida en modo seguro: {app_name}")
        
        try:
            command = [app_name]
            if args:
                command.extend(args)
            
            # Lanzar aplicación en segundo plano
            process = subprocess.Popen(
                command,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True
            )
            
            self.logger.info(f"Aplicación lanzada: {app_name} (PID: {process.pid})")
            return True
            
        except Exception as e:
            self.logger.error(f"Error lanzando aplicación {app_name}: {e}")
            return False
    
    async def get_running_processes(self) -> List[Dict[str, Any]]:
        """Obtiene lista de procesos en ejecución"""
        
        try:
            # Usar ps en sistemas Unix-like
            result = subprocess.run(
                ['ps', 'aux'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode != 0:
                return []
            
            processes = []
            lines = result.stdout.strip().split('\n')[1:]  # Omitir header
            
            for line in lines:
                parts = line.split(None, 10)
                if len(parts) >= 11:
                    processes.append({
                        'user': parts[0],
                        'pid': int(parts[1]),
                        'cpu': float(parts[2]),
                        'memory': float(parts[3]),
                        'command': parts[10]
                    })
            
            return processes
            
        except Exception as e:
            self.logger.error(f"Error obteniendo procesos: {e}")
            return []
    
    async def kill_process(self, pid: int, force: bool = False) -> bool:
        """Termina un proceso"""
        
        if self.safe_mode and not force:
            raise PermissionError("Terminación de procesos requiere confirmación en modo seguro")
        
        try:
            import signal
            os.kill(pid, signal.SIGTERM if not force else signal.SIGKILL)
            
            self.logger.info(f"Proceso terminado: {pid}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error terminando proceso {pid}: {e}")
            return False
    
    # === NAVEGACIÓN WEB ===
    
    async def _load_web_bookmarks(self):
        """Carga marcadores web"""
        if self.bookmarks_path.exists():
            try:
                with open(self.bookmarks_path, 'r', encoding='utf-8') as f:
                    self.bookmarks = json.load(f)
            except Exception as e:
                self.logger.warning(f"Error cargando marcadores: {e}")
                self.bookmarks = {}
        else:
            self.bookmarks = {}
    
    async def open_url(self, url: str, browser: str = None) -> bool:
        """Abre una URL en el navegador"""
        
        try:
            if browser:
                webbrowser.get(browser).open(url)
            else:
                webbrowser.open(url)
            
            self.logger.info(f"URL abierta: {url}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error abriendo URL {url}: {e}")
            return False
    
    async def add_bookmark(self, title: str, url: str, category: str = "general") -> bool:
        """Añade un marcador"""
        
        try:
            if category not in self.bookmarks:
                self.bookmarks[category] = []
            
            bookmark = {
                'title': title,
                'url': url,
                'added_at': datetime.now().isoformat(),
                'visits': 0
            }
            
            self.bookmarks[category].append(bookmark)
            
            # Guardar marcadores
            with open(self.bookmarks_path, 'w', encoding='utf-8') as f:
                json.dump(self.bookmarks, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Marcador añadido: {title}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error añadiendo marcador: {e}")
            return False
    
    async def get_bookmarks(self, category: str = None) -> List[Dict[str, Any]]:
        """Obtiene marcadores"""
        
        if category:
            return self.bookmarks.get(category, [])
        else:
            all_bookmarks = []
            for cat_bookmarks in self.bookmarks.values():
                all_bookmarks.extend(cat_bookmarks)
            return all_bookmarks
    
    async def search_web(self, query: str, engine: str = "google") -> str:
        """Realiza búsqueda web"""
        
        search_engines = {
            'google': 'https://www.google.com/search?q={}',
            'bing': 'https://www.bing.com/search?q={}',
            'duckduckgo': 'https://duckduckgo.com/?q={}'
        }
        
        if engine not in search_engines:
            engine = 'google'
        
        search_url = search_engines[engine].format(query.replace(' ', '+'))
        
        if await self.open_url(search_url):
            return search_url
        else:
            return None
    
    # === UTILIDADES ===
    
    async def _is_safe_path(self, path: str) -> bool:
        """Verifica si una ruta es segura para acceder"""
        
        if not self.safe_mode:
            return True
        
        try:
            abs_path = Path(path).resolve()
            
            # Verificar si está en directorios permitidos
            for allowed_dir in self.allowed_directories:
                if str(abs_path).startswith(str(Path(allowed_dir).resolve())):
                    return True
            
            return False
            
        except Exception:
            return False
    
    async def get_system_info(self) -> Dict[str, Any]:
        """Obtiene información del sistema"""
        
        try:
            import platform
            import psutil
            
            info = {
                'platform': platform.system(),
                'platform_version': platform.version(),
                'architecture': platform.architecture()[0],
                'processor': platform.processor(),
                'hostname': platform.node(),
                'python_version': platform.python_version(),
                'cpu_count': psutil.cpu_count(),
                'memory_total': psutil.virtual_memory().total,
                'memory_available': psutil.virtual_memory().available,
                'disk_usage': {}
            }
            
            # Información de discos
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    info['disk_usage'][partition.mountpoint] = {
                        'total': usage.total,
                        'used': usage.used,
                        'free': usage.free
                    }
                except PermissionError:
                    continue
            
            return info
            
        except Exception as e:
            self.logger.error(f"Error obteniendo información del sistema: {e}")
            return {}
    
    async def execute_command(self, command: str, safe_only: bool = True) -> Dict[str, Any]:
        """Alias para execute_system_command para compatibilidad"""
        return await self.execute_system_command(command, safe_only)
    
    async def execute_system_command(self, command: str, safe_only: bool = True) -> Dict[str, Any]:
        """Ejecuta un comando del sistema"""
        
        if safe_only or self.safe_mode:
            # Comandos seguros permitidos
            safe_commands = [
                'ls', 'dir', 'pwd', 'whoami', 'date', 'time',
                'ps', 'top', 'df', 'du', 'free', 'uptime',
                'cat', 'head', 'tail', 'wc', 'grep', 'find'
            ]
            
            command_name = command.split()[0]
            if command_name not in safe_commands:
                raise PermissionError(f"Comando no permitido: {command_name}")
        
        try:
            result = subprocess.run(
                command.split(),
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return {
                'success': result.returncode == 0,
                'return_code': result.returncode,
                'stdout': result.stdout,
                'stderr': result.stderr,
                'command': command
            }
            
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'error': 'Command timed out',
                'command': command
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'command': command
            }
    
    def get_integration_stats(self) -> Dict[str, Any]:
        """Obtiene estadísticas de las integraciones"""
        
        stats = {
            'initialized': self.initialized,
            'safe_mode': self.safe_mode,
            'allowed_directories': len(self.allowed_directories),
            'blocked_extensions': len(self.blocked_extensions),
            'bookmarks_count': sum(len(bookmarks) for bookmarks in self.bookmarks.values()),
            'bookmark_categories': len(self.bookmarks)
        }
        
        # Estadísticas de calendario
        try:
            conn = sqlite3.connect(self.calendar_db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM events")
            stats['calendar_events'] = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM reminders WHERE sent = FALSE")
            stats['pending_reminders'] = cursor.fetchone()[0]
            
            conn.close()
        except Exception:
            stats['calendar_events'] = 0
            stats['pending_reminders'] = 0
        
        return stats
