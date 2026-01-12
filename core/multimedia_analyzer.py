
"""
Multimedia Analyzer - Análisis de contenido multimedia
Maneja descarga, transcripción y análisis de videos y audio
"""

import os
import asyncio
import tempfile
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from pathlib import Path

try:
    import whisper
    import pytube
    import cv2
    from moviepy.editor import VideoFileClip
except ImportError as e:
    print(f"Advertencia: Algunas librerías multimedia no están disponibles: {e}")

from utils.logger import get_logger

@dataclass
class MediaContent:
    """Estructura para contenido multimedia"""
    url: str
    title: str
    duration: float
    file_path: Optional[str] = None
    transcript: Optional[str] = None
    summary: Optional[str] = None
    key_concepts: Optional[List[str]] = None

class MultimediaAnalyzer:
    """Analizador de contenido multimedia"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = get_logger(__name__)
        
        # Configuraciones
        self.download_path = config.get('download_path', 'data/downloads')
        self.whisper_model = config.get('whisper_model', 'base')
        self.max_video_duration = config.get('max_video_duration', 3600)  # 1 hora
        
        # Modelos
        self.whisper_instance = None
        
        # Crear directorio de descargas
        os.makedirs(self.download_path, exist_ok=True)
    
    async def initialize(self):
        """Inicializa el analizador multimedia"""
        self.logger.info("Inicializando analizador multimedia...")
        
        try:
            # Cargar modelo Whisper
            await self._load_whisper_model()
            
            self.logger.info("Analizador multimedia inicializado correctamente")
            
        except Exception as e:
            self.logger.error(f"Error inicializando analizador multimedia: {e}")
            raise
    
    async def analyze_content(self, intent: Dict[str, Any], command) -> bool:
        """Analiza contenido multimedia según el intent"""
        action_type = intent.get('action', 'unknown')
        entities = intent.get('entities', {})
        
        self.logger.info(f"Analizando contenido multimedia: {action_type}")
        
        try:
            if action_type == 'analyze_media':
                return await self._analyze_media(entities)
            elif action_type == 'download_video':
                return await self._download_video(entities)
            elif action_type == 'transcribe_audio':
                return await self._transcribe_audio(entities)
            else:
                self.logger.warning(f"Acción desconocida: {action_type}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error analizando contenido: {e}")
            return False
    
    async def _analyze_media(self, entities: Dict[str, Any]) -> bool:
        """Analiza contenido multimedia completo"""
        youtube_id = entities.get('youtube_id')
        analysis_type = entities.get('analysis_type', 'transcribir')
        
        if not youtube_id:
            self.logger.error("No se proporcionó ID de YouTube")
            return False
        
        try:
            # Descargar video
            media_content = await self._download_youtube_video(youtube_id)
            if not media_content:
                return False
            
            # Transcribir audio
            if analysis_type in ['transcribir', 'analizar', 'resumir']:
                transcript = await self._transcribe_video(media_content.file_path)
                media_content.transcript = transcript
            
            # Analizar contenido si se requiere
            if analysis_type in ['analizar', 'resumir']:
                summary = await self._analyze_transcript(transcript)
                media_content.summary = summary
                
                key_concepts = await self._extract_key_concepts(transcript)
                media_content.key_concepts = key_concepts
            
            # Guardar resultados
            await self._save_analysis_results(media_content)
            
            self.logger.info(f"Análisis completado para: {media_content.title}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error en análisis multimedia: {e}")
            return False
    
    async def _download_video(self, entities: Dict[str, Any]) -> bool:
        """Descarga un video de YouTube"""
        youtube_id = entities.get('youtube_id')
        if not youtube_id:
            self.logger.error("No se proporcionó ID de YouTube")
            return False
        
        try:
            media_content = await self._download_youtube_video(youtube_id)
            return media_content is not None
            
        except Exception as e:
            self.logger.error(f"Error descargando video: {e}")
            return False
    
    async def _transcribe_audio(self, entities: Dict[str, Any]) -> bool:
        """Transcribe un archivo de audio"""
        file_path = entities.get('file_path')
        if not file_path or not os.path.exists(file_path):
            self.logger.error("Archivo de audio no encontrado")
            return False
        
        try:
            transcript = await self._transcribe_audio_file(file_path)
            if transcript:
                # Guardar transcripción
                transcript_path = file_path.replace('.mp3', '_transcript.txt')
                with open(transcript_path, 'w', encoding='utf-8') as f:
                    f.write(transcript)
                
                self.logger.info(f"Transcripción guardada: {transcript_path}")
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Error transcribiendo audio: {e}")
            return False
    
    async def _download_youtube_video(self, video_id: str) -> Optional[MediaContent]:
        """Descarga un video de YouTube"""
        try:
            if 'pytube' not in globals():
                self.logger.error("pytube no disponible")
                return None
            
            url = f"https://www.youtube.com/watch?v={video_id}"
            self.logger.info(f"Descargando video: {url}")
            
            # Crear objeto YouTube
            yt = pytube.YouTube(url)
            
            # Verificar duración
            if yt.length > self.max_video_duration:
                self.logger.warning(f"Video demasiado largo: {yt.length}s")
                return None
            
            # Descargar audio
            audio_stream = yt.streams.filter(only_audio=True).first()
            if not audio_stream:
                self.logger.error("No se encontró stream de audio")
                return None
            
            # Generar nombre de archivo
            safe_title = "".join(c for c in yt.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
            filename = f"{safe_title}_{video_id}.mp4"
            file_path = os.path.join(self.download_path, filename)
            
            # Descargar
            audio_stream.download(output_path=self.download_path, filename=filename)
            
            # Crear objeto MediaContent
            media_content = MediaContent(
                url=url,
                title=yt.title,
                duration=yt.length,
                file_path=file_path
            )
            
            self.logger.info(f"Video descargado: {filename}")
            return media_content
            
        except Exception as e:
            self.logger.error(f"Error descargando video de YouTube: {e}")
            return None
    
    async def _transcribe_video(self, video_path: str) -> Optional[str]:
        """Transcribe el audio de un video"""
        try:
            # Extraer audio del video
            audio_path = await self._extract_audio_from_video(video_path)
            if not audio_path:
                return None
            
            # Transcribir audio
            transcript = await self._transcribe_audio_file(audio_path)
            
            # Limpiar archivo temporal de audio
            if audio_path != video_path:
                try:
                    os.remove(audio_path)
                except:
                    pass
            
            return transcript
            
        except Exception as e:
            self.logger.error(f"Error transcribiendo video: {e}")
            return None
    
    async def _extract_audio_from_video(self, video_path: str) -> Optional[str]:
        """Extrae audio de un archivo de video"""
        try:
            if 'VideoFileClip' not in globals():
                self.logger.error("moviepy no disponible")
                return video_path  # Asumir que ya es audio
            
            # Crear archivo temporal para audio
            audio_path = video_path.replace('.mp4', '.wav')
            
            # Extraer audio
            video = VideoFileClip(video_path)
            audio = video.audio
            audio.write_audiofile(audio_path, verbose=False, logger=None)
            
            # Cerrar clips
            audio.close()
            video.close()
            
            return audio_path
            
        except Exception as e:
            self.logger.error(f"Error extrayendo audio: {e}")
            return None
    
    async def _transcribe_audio_file(self, audio_path: str) -> Optional[str]:
        """Transcribe un archivo de audio usando Whisper"""
        try:
            if not self.whisper_instance:
                await self._load_whisper_model()
            
            if not self.whisper_instance:
                self.logger.error("Modelo Whisper no disponible")
                return None
            
            self.logger.info(f"Transcribiendo audio: {audio_path}")
            
            # Transcribir
            result = self.whisper_instance.transcribe(audio_path)
            transcript = result.get('text', '')
            
            self.logger.info("Transcripción completada")
            return transcript.strip()
            
        except Exception as e:
            self.logger.error(f"Error transcribiendo audio: {e}")
            return None
    
    async def _analyze_transcript(self, transcript: str) -> Optional[str]:
        """Analiza y resume una transcripción"""
        try:
            if not transcript:
                return None
            
            # Análisis básico por ahora
            # TODO: Implementar análisis más avanzado con NLP
            
            sentences = transcript.split('.')
            word_count = len(transcript.split())
            
            summary = f"""
Resumen del contenido:
- Duración aproximada: {len(sentences)} oraciones
- Palabras totales: {word_count}
- Contenido: {transcript[:200]}...
            """.strip()
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Error analizando transcripción: {e}")
            return None
    
    async def _extract_key_concepts(self, transcript: str) -> List[str]:
        """Extrae conceptos clave de una transcripción"""
        try:
            if not transcript:
                return []
            
            # Análisis básico de palabras frecuentes
            # TODO: Implementar extracción más avanzada
            
            words = transcript.lower().split()
            word_freq = {}
            
            # Filtrar palabras comunes
            stop_words = {'el', 'la', 'de', 'que', 'y', 'a', 'en', 'un', 'es', 'se', 'no', 'te', 'lo', 'le', 'da', 'su', 'por', 'son', 'con', 'para', 'al', 'del', 'los', 'las', 'una', 'como', 'pero', 'sus', 'me', 'ya', 'muy', 'sin', 'sobre', 'ser', 'tiene', 'todo', 'esta', 'fue', 'han', 'hay', 'más', 'si', 'cuando', 'hasta', 'donde', 'quien', 'desde', 'todos', 'durante', 'tanto', 'menos', 'puede', 'hacer', 'tiempo', 'cada', 'mismo', 'otro', 'forma', 'mucho', 'estos', 'estas', 'ese', 'esa', 'esos', 'esas'}
            
            for word in words:
                if len(word) > 3 and word not in stop_words:
                    word_freq[word] = word_freq.get(word, 0) + 1
            
            # Obtener las palabras más frecuentes
            key_concepts = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]
            return [concept[0] for concept in key_concepts]
            
        except Exception as e:
            self.logger.error(f"Error extrayendo conceptos: {e}")
            return []
    
    async def _save_analysis_results(self, media_content: MediaContent):
        """Guarda los resultados del análisis"""
        try:
            # Crear archivo de resultados
            results_path = media_content.file_path.replace('.mp4', '_analysis.txt')
            
            with open(results_path, 'w', encoding='utf-8') as f:
                f.write(f"Análisis de: {media_content.title}\n")
                f.write(f"URL: {media_content.url}\n")
                f.write(f"Duración: {media_content.duration}s\n\n")
                
                if media_content.transcript:
                    f.write("TRANSCRIPCIÓN:\n")
                    f.write(media_content.transcript)
                    f.write("\n\n")
                
                if media_content.summary:
                    f.write("RESUMEN:\n")
                    f.write(media_content.summary)
                    f.write("\n\n")
                
                if media_content.key_concepts:
                    f.write("CONCEPTOS CLAVE:\n")
                    for concept in media_content.key_concepts:
                        f.write(f"- {concept}\n")
            
            self.logger.info(f"Resultados guardados: {results_path}")
            
        except Exception as e:
            self.logger.error(f"Error guardando resultados: {e}")
    
    async def _load_whisper_model(self):
        """Carga el modelo Whisper"""
        try:
            if 'whisper' not in globals():
                self.logger.error("Whisper no disponible")
                return
            
            self.logger.info(f"Cargando modelo Whisper: {self.whisper_model}")
            self.whisper_instance = whisper.load_model(self.whisper_model)
            self.logger.info("Modelo Whisper cargado correctamente")
            
        except Exception as e:
            self.logger.error(f"Error cargando modelo Whisper: {e}")
            self.whisper_instance = None
    
    async def shutdown(self):
        """Cierra el analizador multimedia"""
        self.logger.info("Cerrando analizador multimedia...")
        
        # Limpiar modelo Whisper
        self.whisper_instance = None
        
        self.logger.info("Analizador multimedia cerrado")
