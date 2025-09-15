# src/feature_engineering.py
"""
Módulo de Ingeniería de Características

Contiene toda la lógica de negocio para transformar los datos crudos
en una tabla analítica base (ABT) que servirá como entrada para el
modelo de optimización.
"""
import pandas as pd
from . import config

def calculate_executive_value(df_clientes: pd.DataFrame) -> pd.DataFrame:
    """Calcula el 'valor' de cada ejecutivo basado en su cartera de clientes."""
    conteo_categorias = pd.crosstab(
        df_clientes[config.COLUMNS['cod_ejec']],
        df_clientes[config.COLUMNS['marca_cliente']]
    )
    agg_scores = df_clientes.groupby(config.COLUMNS['cod_ejec']).agg(
        total_clientes=(config.COLUMNS['doc_cli'], 'count'),
        score_total=(config.COLUMNS['score'], 'sum')
    )
    df_valor = pd.merge(agg_scores, conteo_categorias, on=config.COLUMNS['cod_ejec'], how='left').fillna(0)
    df_valor = df_valor.rename(columns={'A': 'clientes_A', 'B': 'clientes_B', 'C': 'clientes_C'})
    return df_valor.reset_index()

def calculate_executive_cost(df_clientes: pd.DataFrame, df_encuesta: pd.DataFrame,
                             df_oportunidades: pd.DataFrame, df_tenencia: pd.DataFrame) -> pd.DataFrame:
    """Calcula el 'costo' en tiempo de cada ejecutivo."""
    df_tenencia.rename(columns={'cod_prod': 'cod_producto'}, inplace=True, errors='ignore')
    df_oportunidades.rename(columns={'cod_prod': 'cod_producto'}, inplace=True, errors='ignore')

    df_encuesta['tiempo_imputado'] = df_encuesta.groupby('cod_producto')['total_promedio_tiempo_min_x_actividad'].transform(lambda x: x.fillna(x.mean()))
    df_encuesta['tiempo_imputado'] = df_encuesta['tiempo_imputado'].fillna(df_encuesta['total_promedio_tiempo_min_x_actividad'].mean())

    df_costos_pivot = df_encuesta.pivot_table(index='cod_producto', columns='etapa_del_producto', values='tiempo_imputado', fill_value=0)
    etapas_venta = [col for col in ['Venta', 'Instrumentación', 'Conexión'] if col in df_costos_pivot.columns]
    costo_lookup = pd.DataFrame(index=df_costos_pivot.index)
    costo_lookup['costo_venta'] = df_costos_pivot[etapas_venta].mean(axis=1)
    costo_lookup['costo_postventa'] = df_costos_pivot.get('Postventa', 0)

    costo_venta_cliente = df_oportunidades.merge(costo_lookup['costo_venta'], on='cod_producto', how='left').fillna(0).groupby(config.COLUMNS['doc_cli'])['costo_venta'].sum()
    costo_postventa_cliente = df_tenencia[df_tenencia['usa_producto'] == 1].merge(costo_lookup['costo_postventa'], on='cod_producto', how='left').fillna(0).groupby(config.COLUMNS['doc_cli'])['costo_postventa'].sum()
    df_costo_cliente = pd.concat([costo_venta_cliente, costo_postventa_cliente], axis=1).fillna(0)
    df_costo_cliente['costo_total_cliente'] = df_costo_cliente['costo_venta'] + df_costo_cliente['costo_postventa']

    cli_ejec_map = df_clientes[[config.COLUMNS['doc_cli'], config.COLUMNS['cod_ejec']]].drop_duplicates()
    costo_total_ejecutivo = df_costo_cliente.merge(cli_ejec_map, on=config.COLUMNS['doc_cli']).groupby(config.COLUMNS['cod_ejec'])['costo_total_cliente'].sum()
    return costo_total_ejecutivo.reset_index().rename(columns={'costo_total_cliente': 'costo_total_anual_min'})

def create_abt(df_valor_ejecutivo: pd.DataFrame, df_costo_ejecutivo: pd.DataFrame,
               df_ecas: pd.DataFrame, df_clientes: pd.DataFrame) -> pd.DataFrame:
    """Construye la Tabla Analítica Base (ABT) final."""
    df_abt = pd.merge(df_valor_ejecutivo, df_costo_ejecutivo, on=config.COLUMNS['cod_ejec'], how='left').fillna(0)

    mapa_zona_ecas = df_ecas[[config.COLUMNS['cod_ejec'], config.COLUMNS['cod_region_ejec']]].drop_duplicates()
    df_abt = pd.merge(df_abt, mapa_zona_ecas, on=config.COLUMNS['cod_ejec'], how='left')

    mapa_zona_moda = df_clientes.groupby(config.COLUMNS['cod_ejec'])[config.COLUMNS['cod_region_ejec']].agg(lambda x: x.mode()[0] if not x.empty else None).reset_index()
    mapa_zona_moda.rename(columns={config.COLUMNS['cod_region_ejec']: 'zona_imputada'}, inplace=True)
    df_abt = pd.merge(df_abt, mapa_zona_moda, on=config.COLUMNS['cod_ejec'], how='left')
    
    # --- AJUSTE FINAL: Corregir FutureWarning ---
    df_abt[config.COLUMNS['cod_region_ejec']] = df_abt[config.COLUMNS['cod_region_ejec']].fillna(df_abt['zona_imputada'])
    # --- FIN DEL AJUSTE ---
    
    df_abt.dropna(subset=[config.COLUMNS['cod_region_ejec']], inplace=True)
    df_abt[config.COLUMNS['cod_region_ejec']] = df_abt[config.COLUMNS['cod_region_ejec']].astype(int)

    p = config.OPTIMIZATION_PARAMS
    df_abt['valor_ponderado'] = (
        df_abt['clientes_A'] * p['weight_A'] +
        df_abt['clientes_B'] * p['weight_B'] +
        df_abt['score_total'] * p['weight_score']
    )
    return df_abt