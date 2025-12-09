#!/usr/bin/env python
"""
Script de entrada para PyInstaller.
Este archivo se crea temporalmente durante la compilación.
"""
import uvicorn

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=False)

