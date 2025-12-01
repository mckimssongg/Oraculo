import numpy as np
from django.db.models import Sum
from .models import Categoria, Transaccion

def simular_futuro(saldo_inicial, dias=30, n_sims=10000):
    """
    Motor Estocástico de Predicción Financiera.
    Utiliza vectorización de NumPy para simular 10,000 futuros posibles en milisegundos.
    """
    
    # 1. Obtener parámetros de distribuciones (de la BD)
    # Filtramos solo categorías variables para la estocasticidad
    cats_variables = Categoria.objects.filter(tipo='VARIABLE')
    
    # Si no hay historial, usamos valores por defecto conservadores
    if not cats_variables.exists():
        mu_gasto_diario_total = 50.0 
        sigma_gasto_diario_total = 20.0
    else:
        # Sumamos las medias y varianzas (asumiendo independencia para simplificar)
        # Var(A + B) = Var(A) + Var(B)
        mu_gasto_diario_total = sum(c.media_diaria_estimada for c in cats_variables)
        # La desviación estándar total es la raíz cuadrada de la suma de las varianzas
        varianza_total = sum(c.std_diaria_estimada**2 for c in cats_variables)
        sigma_gasto_diario_total = np.sqrt(varianza_total)
        
        if mu_gasto_diario_total <= 0: mu_gasto_diario_total = 50.0
        if sigma_gasto_diario_total <= 0: sigma_gasto_diario_total = 10.0

    # 2. Conversión a parámetros LogNormal
    # La LogNormal se define por mu y sigma de la variable logarítmica subyacente
    # Fórmulas de conversión del método de momentos:
    term_var = (sigma_gasto_diario_total / mu_gasto_diario_total) ** 2
    sigma_ln = np.sqrt(np.log(1 + term_var))
    mu_ln = np.log(mu_gasto_diario_total) - 0.5 * sigma_ln**2
    
    # 3. Generar Matriz de Choques (Gastos Variables)
    # Generamos una matriz gigante de (10000 filas x 30 columnas)
    # Cada celda es el gasto variable de un día en un universo posible
    gastos_variables = np.random.lognormal(mu_ln, sigma_ln, (n_sims, dias))
    
    # 4. Matriz de Flujos Deterministas (Ingresos y Costos Fijos)
    flujos_fijos = np.zeros(dias)
    
    # Aquí podrías integrar lógica de fechas específicas (ej. día 15 y 30)
    # Por simplicidad en esta versión v1, asumimos que los costos fijos se prorratean
    # o se restan al inicio. Para hacerlo perfecto, necesitaríamos un modelo de "Recurrencia".
    # Vamos a obtener los costos fijos mensuales y dividirlos (simplificación)
    costos_fijos_mensuales = 0 # Esto debería venir de Categoria.objects.filter(tipo='FIJO')...
    # flujos_fijos[:] -= (costos_fijos_mensuales / 30) 
    
    # 5. Calcular trayectorias acumuladas
    # Flujo neto = (Ingresos - Fijos) - Variables Aleatorios
    flujo_neto_diario = flujos_fijos - gastos_variables
    
    # Creamos la matriz de saldos acumulados
    trayectorias = np.zeros((n_sims, dias))
    
    # Día 1
    trayectorias[:, 0] = float(saldo_inicial) + flujo_neto_diario[:, 0]
    
    # Días 2 a N (Acumulativo)
    for t in range(1, dias):
        trayectorias[:, t] = trayectorias[:, t-1] + flujo_neto_diario[:, t]
        
    # 6. Resultados Estadísticos
    # ¿En cuántos universos terminamos en rojo?
    prob_ruina = np.mean(np.any(trayectorias < 0, axis=1)) * 100
    
    # Calculamos percentiles para dibujar el "Fan Chart"
    # P10 (Muy pesimista), P25, P50 (Mediana), P75, P90 (Muy optimista)
    percentiles = np.percentile(trayectorias, [10, 25, 50, 75, 90], axis=0)
    
    return {
        "probabilidad_ruina": round(prob_ruina, 2),
        "dias": list(range(1, dias + 1)),
        "chart_data": {
            "p10": percentiles[0].tolist(),
            "p25": percentiles[1].tolist(),
            "p50": percentiles[2].tolist(),
            "p75": percentiles[3].tolist(),
            "p90": percentiles[4].tolist(),
        }
    }