# src/data_loader.py
"""
Módulo de Carga de Datos

Responsable de leer los archivos CSV desde las rutas definidas en la
configuración y devolverlos como DataFrames de pandas.
"""
import pandas as pd
from typing import Dict

def load_data(file_paths: Dict[str, str]) -> Dict[str, pd.DataFrame]:
    """Carga múltiples archivos CSV en un diccionario de DataFrames.

    Itera sobre un diccionario de rutas de archivo, lee cada CSV y lo
    almacena en un nuevo diccionario con el mismo key. Maneja errores

    Args:
        file_paths (Dict[str, str]): Diccionario con claves de identificación
                                     y rutas a los archivos CSV.

    Returns:
        Dict[str, pd.DataFrame]: Diccionario que contiene los DataFrames cargados.
    """
    dataframes = {}
    for key, path in file_paths.items():
        if key == "output":
            continue
        try:
            dataframes[key] = pd.read_csv(path, encoding='utf-8')
        except FileNotFoundError:
            raise FileNotFoundError(f"Error: Archivo no encontrado en la ruta: {path}")
        except Exception as e:
            raise Exception(f"Error al cargar el archivo {path}: {e}")
    return dataframes