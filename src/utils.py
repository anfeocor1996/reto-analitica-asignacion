# src/utils.py
"""
Módulo de Utilidades

Contiene funciones de soporte y configuración transversal, como el logging.
"""
import logging

def setup_logging():
    """Configura el sistema de logging para la aplicación.

    Establece un formato estándar y un nivel de información para los logs,
    permitiendo un seguimiento claro de la ejecución del proceso.

    Returns:
        logging.Logger: Objeto logger configurado.
    """
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    return logging.getLogger(__name__)