#!/usr/bin/env bash

# Ir a la carpeta del proyecto
cd "$(dirname "$0")" || exit 1

echo "================================"
echo "   SPOTIFY LYRICS OVERLAY 2.0"
echo "================================"

# Comprobar entorno virtual
if [ ! -f "venv/Scripts/python.exe" ]; then
    echo "ERROR: No se encuentra el entorno virtual."
    echo "Ejecuta primero la instalación."
    read -r -p "Presiona Enter para salir..."
    exit 1
fi

# Ejecutar aplicación
./venv/Scripts/python.exe src/main.py

echo "Aplicación finalizada."
