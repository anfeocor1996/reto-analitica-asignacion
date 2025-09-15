# src/main.py
"""
Punto de Entrada Principal (Orquestador)

Este script ejecuta el flujo completo del proceso de asignación:
1. Carga los datos.
2. Realiza la ingeniería de características para crear la ABT.
3. Ejecuta el modelo de optimización.
4. Genera el archivo de salida con las asignaciones finales.
5. Calcula y muestra la métrica de cobertura de clientes prioritarios.
"""
import pandas as pd
from . import config, data_loader, feature_engineering, optimization_model, utils

def main():
    """Función principal que orquesta todo el proceso."""
    logger = utils.setup_logging()
    
    try:
        # 1. Carga de Datos
        logger.info("Iniciando la carga de archivos de datos...")
        all_data = data_loader.load_data(config.FILE_PATHS)
        logger.info("Todos los datos han sido cargados exitosamente.")

        # 2. Ingeniería de Características
        logger.info("Iniciando ingeniería de características...")
        df_valor = feature_engineering.calculate_executive_value(all_data['clientes'])
        df_costo = feature_engineering.calculate_executive_cost(
            all_data['clientes'], all_data['encuesta'],
            all_data['oportunidades'], all_data['tenencia']
        )
        abt_ejecutivos = feature_engineering.create_abt(
            df_valor, df_costo, all_data['ecas'], all_data['clientes']
        )
        logger.info(f"ABT final construida con {len(abt_ejecutivos)} ejecutivos.")
        
        # Preparar datos de gerentes
        df_gerentes = all_data['capacidad_gerentes'][['cod_gte_inv', 'cod_region_gte_inv', 'tiempo_restante']].rename(
            columns={'tiempo_restante': 'capacidad_anual_min'}
        ).dropna()
        logger.info(f"Datos de {len(df_gerentes)} gerentes listos para optimizar.")

        # 3. Modelo de Optimización
        logger.info("Iniciando optimización con solver MILP (PuLP)...")
        df_asignacion_final = optimization_model.solve_assignment_problem(abt_ejecutivos, df_gerentes)

        if df_asignacion_final.empty:
            logger.warning("El modelo de optimización no encontró una solución óptima.")
            return

        logger.info(f"Optimización completada. Total de ejecutivos asignados: {len(df_asignacion_final)}")

        # 4. Generación de Salida
        logger.info("Generando archivo de salida final...")
        
        df_clientes_asignados = pd.merge(all_data['clientes'], df_asignacion_final, on=config.COLUMNS['cod_ejec'], how='inner')
        map_gte_doc = all_data['planta_comercial'][['cod_gte_inv', 'num_doc_gte_inv']].drop_duplicates()
        
        df_entregable = pd.merge(
            df_clientes_asignados, 
            map_gte_doc, 
            left_on='cod_gte_inv_y',
            right_on='cod_gte_inv',
            how='left',
            suffixes=('_original', '_asignado')
        )

        df_entregable_final = df_entregable[[
            'num_doc_cli', 'cod_tipo_doc_cli', 'cod_ejec_bco',
            'num_doc_gte_inv_asignado', 'cod_gte_inv_y'
        ]].rename(columns={
            'num_doc_gte_inv_asignado': 'num_doc_gte_inv',
            'cod_gte_inv_y': 'cod_gte_inv'
        })
        
        output_path = config.FILE_PATHS["output"]
        df_entregable_final.to_csv(output_path, index=False, encoding='utf-8')
        logger.info(f"Proceso finalizado. Archivo '{output_path.name}' generado con {len(df_entregable_final)} clientes.")

        # --- BLOQUE NUEVO: CÁLCULO DE MÉTRICA FINAL ---
        logger.info("="*50)
        logger.info("Calculando métrica final de cobertura...")

        # 'y' es el total de clientes en el universo original.
        df_clientes_original = all_data['clientes']
        y = len(df_clientes_original)

        # Para calcular 'x', unimos los clientes asignados con sus datos originales
        # para obtener su tipo (marca_mac_inv).
        clientes_asignados_con_tipo = pd.merge(
            df_entregable_final[['num_doc_cli']], 
            df_clientes_original[['num_doc_cli', 'marca_mac_inv']],
            on='num_doc_cli',
            how='inner'
        )
        
        # Filtramos solo por los clientes de tipo A y B que fueron asignados.
        clientes_A_y_B_asignados = clientes_asignados_con_tipo[
            clientes_asignados_con_tipo['marca_mac_inv'].isin(['A', 'B'])
        ]
        x = len(clientes_A_y_B_asignados)

        # Calculamos la métrica final, evitando la división por cero.
        metrica_cobertura = x / y if y > 0 else 0

        logger.info(f"Clientes tipo A y B asignados (x): {x}")
        logger.info(f"Total de clientes por asignar (y): {y}")
        logger.info(f"MÉTRICA DE COBERTURA (x/y): {metrica_cobertura:.4f}")
        logger.info("="*50)
        # --- FIN DEL BLOQUE NUEVO ---

    except FileNotFoundError as e:
        logger.error(e)
    except Exception as e:
        logger.error(f"Un error inesperado ocurrió: {e}")

if __name__ == "__main__":
    main()