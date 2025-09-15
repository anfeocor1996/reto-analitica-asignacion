# README para Evaluadores: Modelo de Optimización de Carteras

## Resumen del Proyecto

Este documento proporciona una guía completa para la evaluación del proyecto. El objetivo de este desarrollo es asignar carteras de clientes, gestionadas por ejecutivos, a gerentes comerciales de manera eficiente y basada en datos.

La solución implementada utiliza un **modelo de Programación Lineal Entera Mixta (MILP)** para maximizar el valor total de las carteras asignadas, sujeto a restricciones de negocio fundamentales como la capacidad de gestión de los gerentes y su zona geográfica. El código ha sido desarrollado siguiendo principios de **Arquitectura Limpia** para garantizar su mantenibilidad, escalabilidad y legibilidad.

---

## Arquitectura del Código

El proyecto está estructurado en módulos con responsabilidades únicas, lo que facilita su comprensión y evaluación.

```
/proyecto-asignacion/
|
|-- /data/                  <-- Aquí deben ubicarse los archivos CSV de entrada.
|-- /src/                   <-- Contiene todo el código fuente.
|   |-- config.py           # Módulo de configuración central (rutas, parámetros).
|   |-- data_loader.py      # Módulo responsable de cargar los datos.
|   |-- feature_engineering.py # Módulo con toda la lógica de negocio.
|   |-- optimization_model.py  # Módulo que define y resuelve el modelo de optimización.
|   |-- main.py             # Orquestador que ejecuta el pipeline completo.
|   |-- utils.py            # Funciones de utilidad (configuración de logs).
|
|-- .gitignore              # Archivos y carpetas ignorados por Git.
|-- README.md               # Este documento.
|-- requirements.txt        # Dependencias de Python.
```

---

## Guía de Ejecución

Para ejecutar y validar el proyecto, por favor, siga los siguientes pasos.

### Prerrequisitos

* Git
* Python (versión 3.9 o superior)

### Pasos de Instalación

1.  **Clonar el Repositorio**
    ```bash
    git clone https://github.com/anfeocor1996/proyecto-asignacion-clientes.git
    ```

2.  **Preparar los Datos**
    Asegúrese de que todos los archivos `.csv` proporcionados para el ejercicio se encuentren dentro de la carpeta `/data`.

3.  **Crear y Activar el Entorno Virtual**
    Esto aísla las dependencias del proyecto.
    ```bash
    # Crear el entorno
    python -m venv venv

    # Activar en Windows
    .\venv\Scripts\activate

    # Activar en macOS/Linux
    source venv/bin/activate
    ```

4.  **Instalar Dependencias**
    El siguiente comando instalará todas las librerías necesarias (`pandas`, `pulp`, etc.).
    ```bash
    pip install -r requirements.txt
    ```

### Ejecución del Pipeline

Una vez completada la instalación, ejecute el pipeline completo con un único comando desde la carpeta raíz del proyecto:

```bash
python -m src.main
```

---

## Resultados Esperados

Al ejecutar el comando anterior, ocurrirán dos cosas:

1.  **Salida en Consola:** El script imprimirá en la consola un log detallado del proceso, mostrando cada etapa (carga de datos, optimización, etc.). Al finalizar, mostrará el cálculo de la métrica de evaluación del modelo, como se ve a continuación:

    ```
    ...
    INFO - Proceso finalizado. Archivo 'resultado_asignacion_optima.csv' generado con X clientes.
    INFO - ==================================================
    INFO - Calculando métrica final de cobertura...
    INFO - Clientes tipo A y B asignados (x): [Número]
    INFO - Total de clientes por asignar (y): [Número]
    INFO - MÉTRICA DE COBERTURA (x/y): [Valor]
    INFO - ==================================================
    ```

2.  **Archivo de Resultados:** Se generará un archivo llamado `resultado_asignacion_optima.csv` en la carpeta raíz del proyecto. Este archivo contiene la tabla final con la asignación de cada cliente a su respectivo gerente.

---

## 📊 Métrica de Evaluación

El éxito del modelo se mide a través de una métrica de cobertura de clientes prioritarios, definida como:

$$
\text{Métrica de Cobertura} = \frac{x}{y}
$$

Donde:
* **x** = Número de clientes de tipo **A** y **B** que fueron exitosamente asignados.
* **y** = Número total de clientes en el universo original a asignar.