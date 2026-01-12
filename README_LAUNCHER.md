
# Alice v0.1 Launcher

## Descripción

El Alice Launcher es un sistema completo de lanzamiento para Alice v0.1 que proporciona:

- ✅ Verificación automática de dependencias
- 🔧 Instalación automática de librerías
- 🧠 Descarga de modelos NLP (spaCy, NLTK)
- 💬 Interfaz de chat interactiva
- 📊 Monitoreo del sistema
- 🔄 Sistema de backup automático
- 🎨 Interfaz colorida y amigable

## Instalación y Uso

### Uso Básico

```bash
# Ejecutar launcher completo
python alice_launcher.py

# Solo verificar dependencias
python alice_launcher.py --check

# Modo debug
python alice_launcher.py --debug
```

### Primera Ejecución

El launcher automáticamente:

1. Verifica la versión de Python (3.8+ requerido)
2. Crea y activa entorno virtual
3. Instala todas las dependencias necesarias
4. Descarga modelos de spaCy y NLTK
5. Configura directorios del proyecto
6. Crea configuración por defecto
7. Inicializa Alice v0.1

### Comandos Disponibles

#### Comandos del Sistema
- `help` - Mostrar ayuda y comandos disponibles
- `status` - Mostrar estado del sistema y estadísticas
- `config` - Configurar parámetros del sistema
- `backup` - Crear backup de datos importantes
- `restore` - Restaurar desde backup
- `debug` - Activar/desactivar modo debug
- `clear` - Limpiar historial de chat
- `exit` - Salir del launcher
- `restart` - Reiniciar Alice

#### Comandos de Alice
- `personality` - Cambiar personalidad de Alice
- `memory` - Gestionar sistema de memoria
- `learn` - Enseñar algo nuevo a Alice
- `forget` - Hacer que Alice olvide algo
- `stats` - Mostrar estadísticas de uso
- `export` - Exportar datos de Alice
- `import` - Importar datos a Alice

## Características

### Verificación Automática
- Versión de Python
- Entorno virtual
- Dependencias de Python
- Modelos de NLP
- Estructura de directorios

### Interfaz Interactiva
- Chat en tiempo real con Alice
- Colores y formato atractivo
- Historial de conversación
- Comandos integrados
- Ayuda contextual

### Monitoreo del Sistema
- Uso de memoria y CPU
- Espacio en disco
- Estado de Alice
- Estadísticas de uso
- Detección de errores

### Sistema de Backup
- Backup automático de configuración
- Historial de chat
- Estado de Alice
- Datos de memoria
- Restauración fácil

## Configuración

### Archivo de Configuración

El launcher utiliza `launcher_config.json` para configuración avanzada:

```json
{
  "launcher": {
    "auto_check_dependencies": true,
    "auto_download_models": true,
    "show_system_info": true,
    "backup_on_exit": false,
    "max_chat_history": 1000,
    "colors_enabled": true,
    "debug_mode": false
  },
  "alice_default": {
    "system": {
      "max_history": 1000,
      "auto_save": true,
      "backup_interval": 3600
    },
    "memory": {
      "max_episodic_memories": 10000,
      "max_semantic_memories": 5000
    }
  }
}
```

### Variables de Entorno

```bash
# Opcional: Configurar directorio de datos
export ALICE_DATA_DIR="/path/to/data"

# Opcional: Nivel de log
export ALICE_LOG_LEVEL="DEBUG"

# Opcional: Desactivar colores
export ALICE_NO_COLOR="1"
```

## Estructura de Archivos

```
Alice_v0.1/
├── alice_launcher.py          # Launcher principal
├── cli_helpers.py             # Utilidades CLI
├── launcher_config.json       # Configuración del launcher
├── README_LAUNCHER.md         # Esta documentación
├── config/
│   └── alice_config.json      # Configuración de Alice
├── data/
│   ├── backups/              # Backups automáticos
│   └── models/               # Modelos descargados
└── logs/
    └── launcher.log          # Logs del launcher
```

## Solución de Problemas

### Error de Dependencias
```bash
# Reinstalar dependencias manualmente
pip install -r requirements_v01.txt

# Verificar instalación
python alice_launcher.py --check
```

### Error de Modelos NLP
```bash
# Descargar modelo spaCy manualmente
python -m spacy download es_core_news_sm

# Descargar datos NLTK manualmente
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
```

### Error de Permisos
```bash
# Dar permisos de ejecución
chmod +x alice_launcher.py

# Ejecutar con Python explícitamente
python3 alice_launcher.py
```

### Modo Debug
```bash
# Activar debug para más información
python alice_launcher.py --debug
```

## Desarrollo

### Agregar Nuevos Comandos

1. Editar `alice_launcher.py`
2. Agregar comando al diccionario `self.commands`
3. Implementar lógica en `interactive_chat()`

### Personalizar Interfaz

1. Modificar clase `Colors` para nuevos colores
2. Editar métodos `print_banner()` y `print_status()`
3. Usar `cli_helpers.py` para funcionalidades avanzadas

### Extender Configuración

1. Modificar `launcher_config.json`
2. Actualizar `default_config` en el launcher
3. Agregar validación en `load_config()`

## Licencia

Parte del proyecto Alice v0.1 - Sistema de Asistente Virtual Inteligente
