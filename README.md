
# Alice - Asistente Virtual Anime Local

Alice es un asistente virtual completamente local con una representación visual de una chica anime 3D. Está diseñado para ayudar en tareas cotidianas mediante comandos de voz, interacción con el sistema operativo y análisis de contenido multimedia, todo funcionando sin depender de internet.

## Características Principales

- 🎭 **Representación visual 3D**: Personaje anime con animaciones y expresiones
- 🎤 **Reconocimiento de voz offline**: Usando Whisper para procesamiento local
- 🖥️ **Automatización de interfaces**: Control completo de mouse, teclado y ventanas
- 📹 **Análisis multimedia**: Descarga y transcripción de videos de YouTube
- 🎮 **Asistencia en videojuegos**: Análisis de pantalla y ayuda contextual
- 🧠 **Sistema de aprendizaje**: Capacidad de aprender nuevos comandos
- 🔒 **Completamente offline**: Sin dependencias de servicios en la nube

## Estructura del Proyecto

```
alice_project/
├── main.py                 # Punto de entrada principal
├── core/                   # Módulos principales
│   ├── alice_core.py      # Núcleo principal del asistente
│   ├── nlp_processor.py   # Procesamiento de lenguaje natural
│   ├── computer_interface.py # Interacción con interfaces
│   ├── multimedia_analyzer.py # Análisis de contenido multimedia
│   ├── game_assistant.py  # Asistencia en videojuegos
│   └── socket_communication.py # Comunicación con Unity
├── utils/                  # Utilidades y helpers
│   ├── logger.py          # Sistema de logging
│   └── helpers.py         # Funciones de utilidad
├── config/                 # Configuraciones
│   ├── settings.py        # Gestor de configuraciones
│   └── alice_config.json  # Archivo de configuración
├── data/                   # Datos y descargas
├── logs/                   # Archivos de log
├── models/                 # Modelos de IA
└── requirements.txt        # Dependencias Python
```

## Instalación

### Requisitos del Sistema

- Python 3.8 o superior
- Windows (recomendado para funcionalidades completas)
- 4GB RAM mínimo, 8GB recomendado
- 2GB espacio libre en disco

### Instalación de Dependencias

1. **Clonar o descargar el proyecto**
   ```bash
   cd alice_project
   ```

2. **Crear entorno virtual**
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

### Configuración Inicial

1. **Configurar Tesseract OCR** (opcional, para análisis de texto en pantalla)
   - Descargar desde: https://github.com/tesseract-ocr/tesseract
   - Agregar al PATH del sistema

2. **Verificar configuración**
   ```bash
   python -c "import pyautogui, cv2, whisper; print('Dependencias principales OK')"
   ```

## Uso

### Ejecución Básica

```bash
python main.py
```

### Comandos de Ejemplo

- **Control de computadora**:
  - "Hacer clic en 500, 300"
  - "Escribir 'Hola mundo'"
  - "Abrir notepad"
  - "Cerrar chrome"

- **Análisis multimedia**:
  - "Analizar video https://youtube.com/watch?v=..."
  - "Transcribir audio"
  - "Resumir contenido"

- **Asistencia en juegos**:
  - "Ayuda con juego"
  - "Observar pantalla"
  - "Analizar gameplay"

- **Comandos del sistema**:
  - "¿Cómo estás?"
  - "Estado del sistema"
  - "Ayuda"

### Configuración

Editar `config/alice_config.json` para personalizar:

- **Logging**: Nivel de logs, archivos de salida
- **Voz**: Modelo Whisper, idioma, umbral de confianza
- **Interfaz**: Delays, modo seguro, intervalos
- **Multimedia**: Ruta de descargas, duración máxima
- **Juegos**: Modo de recursos, intervalo de captura
- **Unity**: Puerto, configuración de conexión

## Desarrollo

### Arquitectura

Alice está construido con una arquitectura modular:

1. **AliceCore**: Coordina todos los módulos
2. **NLPProcessor**: Procesa comandos de lenguaje natural
3. **ComputerInterface**: Maneja automatización de GUI
4. **MultimediaAnalyzer**: Analiza contenido de video/audio
5. **GameAssistant**: Proporciona asistencia en juegos
6. **SocketCommunication**: Comunica con Unity para la interfaz 3D

### Agregar Nuevas Funcionalidades

1. **Crear nuevo módulo** en `core/`
2. **Registrar en AliceCore** para integración
3. **Agregar patrones NLP** en `nlp_processor.py`
4. **Actualizar configuración** si es necesario

### Testing

```bash
# Instalar dependencias de testing
pip install pytest pytest-asyncio

# Ejecutar tests
pytest tests/
```

## Integración con Unity

Alice está diseñado para trabajar con una interfaz 3D en Unity:

1. **Comunicación por sockets** en puerto 12345 (configurable)
2. **Mensajes JSON** para comandos y estados
3. **Tipos de mensaje**: animaciones, expresiones, voz, estado

### Protocolo de Comunicación

```json
{
  "type": "animation",
  "data": {
    "animation": "wave",
    "parameters": {"speed": 1.0}
  },
  "timestamp": 1234567890.123,
  "id": "unique_id"
}
```

## Solución de Problemas

### Problemas Comunes

1. **Error de importación de librerías**
   - Verificar instalación: `pip install -r requirements.txt`
   - Usar entorno virtual

2. **Whisper no funciona**
   - Instalar PyTorch: `pip install torch torchaudio`
   - Verificar modelo: `python -c "import whisper; whisper.load_model('base')"`

3. **pyautogui falla**
   - En Linux: `sudo apt-get install python3-tk python3-dev`
   - Verificar permisos de accesibilidad

4. **OCR no funciona**
   - Instalar Tesseract OCR
   - Configurar PATH correctamente

### Logs y Debugging

- **Logs principales**: `logs/alice.log`
- **Nivel de debug**: Cambiar `logging.level` a `DEBUG` en configuración
- **Logs en consola**: Habilitados por defecto

## Contribución

1. Fork del proyecto
2. Crear rama para feature: `git checkout -b feature/nueva-funcionalidad`
3. Commit cambios: `git commit -am 'Agregar nueva funcionalidad'`
4. Push a la rama: `git push origin feature/nueva-funcionalidad`
5. Crear Pull Request

## Licencia

Este proyecto está bajo la Licencia MIT. Ver `LICENSE` para más detalles.

## Roadmap

### Fase 1 ✅
- [x] Estructura básica del proyecto
- [x] Módulos principales implementados
- [x] Sistema de configuración
- [x] Logging y utilidades

### Fase 2 (En desarrollo)
- [ ] Integración completa con Unity
- [ ] Modelo 3D del personaje
- [ ] Reconocimiento de voz funcional
- [ ] Interfaz web de configuración

### Fase 3 (Planeado)
- [ ] Sistema de plugins
- [ ] Análisis avanzado de multimedia
- [ ] Asistencia inteligente en juegos
- [ ] Empaquetado como ejecutable

## Soporte

Para soporte y preguntas:
- Crear issue en GitHub
- Revisar documentación en `docs/`
- Consultar logs en `logs/alice.log`

---

**Alice - Tu asistente virtual anime local** 🎭✨
