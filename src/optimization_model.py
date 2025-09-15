# src/optimization_model.py
"""
Módulo del Modelo de Optimización

Define y resuelve el problema de Programación Lineal Entera Mixta (MILP)
usando la librería PuLP para encontrar la asignación óptima de ejecutivos
a gerentes.
"""
import pulp
import pandas as pd
from . import config

def solve_assignment_problem(abt_ejecutivos: pd.DataFrame, df_gerentes: pd.DataFrame) -> pd.DataFrame:
    """Resuelve el problema de asignación óptima.

    Maximiza el valor total de las carteras asignadas, sujeto a restricciones
    de capacidad de los gerentes, asignación única por ejecutivo y
    coincidencia de zona geográfica.

    Args:
        abt_ejecutivos (pd.DataFrame): Tabla analítica con datos de ejecutivos.
        df_gerentes (pd.DataFrame): DataFrame con la capacidad de los gerentes.

    Returns:
        pd.DataFrame: DataFrame con las asignaciones óptimas (cod_ejec_bco, cod_gte_inv).
                      Retorna un DataFrame vacío si no hay solución óptima.
    """
    ejecutivos_dict = abt_ejecutivos.set_index(config.COLUMNS['cod_ejec']).to_dict('index')
    gerentes_dict = df_gerentes.set_index(config.COLUMNS['cod_gte']).to_dict('index')

    prob = pulp.LpProblem("Asignacion_Optima_Gerentes_Ejecutivos", pulp.LpMaximize)
    
    # Variable de decisión: 1 si el gerente i es asignado al ejecutivo j, 0 si no.
    assign_vars = pulp.LpVariable.dicts(
        "Assign",
        (gerentes_dict.keys(), ejecutivos_dict.keys()),
        cat='Binary'
    )

    # Función Objetivo: Maximizar el valor ponderado total
    prob += pulp.lpSum(
        ejecutivos_dict[j]['valor_ponderado'] * assign_vars[i][j]
        for i in gerentes_dict for j in ejecutivos_dict
    ), "Valor_Total_Cartera"

    # Restricciones
    # 1. Cada ejecutivo puede ser asignado a un máximo de un gerente.
    for j in ejecutivos_dict:
        prob += pulp.lpSum(assign_vars[i][j] for i in gerentes_dict) <= 1, f"Asignacion_Unica_{j}"

    # 2. La suma del costo de los ejecutivos asignados a un gerente no debe exceder su capacidad.
    for i in gerentes_dict:
        prob += pulp.lpSum(
            ejecutivos_dict[j]['costo_total_anual_min'] * assign_vars[i][j]
            for j in ejecutivos_dict
        ) <= gerentes_dict[i]['capacidad_anual_min'], f"Capacidad_Gerente_{i}"

    # 3. Un gerente solo puede ser asignado a ejecutivos de su misma región.
    for i in gerentes_dict:
        for j in ejecutivos_dict:
            if gerentes_dict[i][config.COLUMNS['cod_region_gte']] != ejecutivos_dict[j][config.COLUMNS['cod_region_ejec']]:
                prob += assign_vars[i][j] == 0, f"Restriccion_Zona_{i}_{j}"

    prob.solve()

    if pulp.LpStatus[prob.status] == 'Optimal':
        asignaciones = [
            {config.COLUMNS['cod_ejec']: j, config.COLUMNS['cod_gte']: i}
            for i in gerentes_dict for j in ejecutivos_dict if assign_vars[i][j].varValue == 1
        ]
        return pd.DataFrame(asignaciones)
    
    return pd.DataFrame()