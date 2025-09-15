# src/config.py
"""
Módulo de Configuración Centralizado

Almacena todas las rutas de archivos, parámetros del modelo y constantes
para facilitar el mantenimiento y la configuración del proyecto.
"""
from pathlib import Path

# --- Rutas del Proyecto ---
# Path(__file__) es la ruta del archivo actual (config.py)
# .parent es la carpeta que lo contiene (src)
# .parent de nuevo es la raíz del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# --- Configuración de Archivos ---
# Usamos el operador '/' de pathlib para unir rutas de forma segura
# en cualquier sistema operativo.
FILE_PATHS = {
    "clientes": DATA_DIR / "pcac_mac_gpi_clientes.csv",
    "encuesta": DATA_DIR / "pcac_encuesta.csv",
    "oportunidades": DATA_DIR / "pcac_oportunidades_comer.csv",
    "tenencia": DATA_DIR / "pcac_mac_gpi_tenencia_prod.csv",
    "planta_comercial": DATA_DIR / "pcac_planta_comercial2.csv",
    "capacidad_gerentes": DATA_DIR / "pcac_capacidad_gerentes.csv",
    "ecas": DATA_DIR / "pcac_mac_gpi_ecas.csv",
    "output": BASE_DIR / "resultado_asignacion_optima.csv"
}

# --- Parámetros de Optimización ---
# Pesos utilizados en la función objetivo para ponderar la importancia
# de diferentes tipos de clientes y su score.
OPTIMIZATION_PARAMS = {
    "weight_A": 100000,
    "weight_B": 1000,
    "weight_score": 1
}

# --- Nombres de Columnas ---
# Definir nombres de columnas como constantes evita errores de tipeo
# y facilita refactorizaciones.
COLUMNS = {
    "cod_ejec": "cod_ejec_bco",
    "cod_gte": "cod_gte_inv",
    "cod_region_ejec": "cod_region_ejec_bco",
    "cod_region_gte": "cod_region_gte_inv",
    "doc_cli": "num_doc_cli",
    "marca_cliente": "marca_mac_inv",
    "score": "score_modelo"
}