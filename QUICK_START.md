# 🚀 Alice v0.1 - Guía de Inicio Rápido

## Inicio Inmediato

### Opción 1: Script de Inicio (Recomendado)
```bash
cd ~/Alice_v0.1
./start_alice.sh
```

### Opción 2: Launcher Directo
```bash
cd ~/Alice_v0.1
.venv/bin/python alice_launcher.py
```

### Opción 3: Solo Verificación
```bash
cd ~/Alice_v0.1
./start_alice.sh --check
```

## Primera Ejecución

El launcher automáticamente:
- ✅ Verifica Python 3.8+
- ✅ Crea entorno virtual
- ✅ Instala dependencias
- ✅ Descarga modelos NLP
- ✅ Configura directorios
- ✅ Inicializa Alice

## Comandos Básicos en el Chat

Una vez iniciado Alice, puedes usar:

### Comandos del Sistema
- `help` - Ver todos los comandos
- `status` - Estado del sistema
- `backup` - Crear backup
- `clear` - Limpiar chat
- `exit` - Salir

### Comandos de Alice
- `personality` - Cambiar personalidad
- `memory` - Gestionar memoria
- `stats` - Ver estadísticas
- `learn` - Enseñar algo nuevo

## Ejemplo de Uso

```
Tú: help
Alice: [Muestra lista de comandos]

Tú: status
Alice: [Muestra estado del sistema]

Tú: Hola Alice, ¿cómo estás?
Alice: [Respuesta de Alice]

Tú: exit
[Cierra el launcher]
```

## Solución de Problemas

### Error de dependencias
```bash
cd ~/Alice_v0.1
.venv/bin/python -m pip install -r requirements_v01.txt
```

### Error de permisos
```bash
chmod +x ~/Alice_v0.1/start_alice.sh
chmod +x ~/Alice_v0.1/alice_launcher.py
```

### Reinstalar entorno virtual
```bash
cd ~/Alice_v0.1
rm -rf .venv
./start_alice.sh
```

## Características del Launcher

- 🔧 **Verificación automática** de dependencias
- 🧠 **Descarga automática** de modelos NLP
- 💬 **Chat interactivo** en tiempo real
- 📊 **Monitoreo del sistema** integrado
- 🔄 **Backup automático** de datos
- 🎨 **Interfaz colorida** y amigable
- 🐛 **Modo debug** para desarrollo

## Archivos Importantes

- `alice_launcher.py` - Launcher principal
- `start_alice.sh` - Script de inicio robusto
- `cli_helpers.py` - Utilidades de interfaz
- `launcher_config.json` - Configuración del launcher
- `config/alice_config.json` - Configuración de Alice
- `README_LAUNCHER.md` - Documentación completa

¡Disfruta usando Alice v0.1! 🎉
