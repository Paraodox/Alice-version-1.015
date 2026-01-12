#!/bin/bash

# Alice v0.1 Starter Script
# Script de inicio robusto que garantiza el uso del entorno virtual

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Directorio del proyecto
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_DIR/.venv"
PYTHON_VENV="$VENV_DIR/bin/python"

echo -e "${BLUE}🚀 Iniciando Alice v0.1...${NC}"

# Verificar si existe el entorno virtual
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}⚠️  Entorno virtual no encontrado. Creando...${NC}"
    python3 -m venv "$VENV_DIR"
fi

# Verificar si existe el ejecutable de Python en el venv
if [ ! -f "$PYTHON_VENV" ]; then
    echo -e "${RED}❌ Error: No se pudo crear el entorno virtual${NC}"
    exit 1
fi

# Activar entorno virtual y ejecutar launcher
echo -e "${GREEN}✅ Usando entorno virtual: $VENV_DIR${NC}"

# Cambiar al directorio del proyecto
cd "$PROJECT_DIR"

# Ejecutar launcher con el Python del entorno virtual
"$PYTHON_VENV" alice_launcher.py "$@"

echo -e "${BLUE}👋 Alice finalizada${NC}"
