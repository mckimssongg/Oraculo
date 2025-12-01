# El Oráculo (Proyecto de Finanzas con IA)

Sistema de predicción financiera de alta frecuencia que utiliza **Simulaciones de Monte Carlo** y **Visión Computacional** local para estimar la probabilidad de insolvencia futura. 

## 1. La Matematica detras
El núcleo del sistema (`backend/finance/engine.py`) no utiliza proyecciones lineales simples. Modela el saldo diario como un proceso estocástico discreto.

### 1.1 Ecuación de Estado

El saldo $S$ en el tiempo $t$ se define por la siguiente ecuación de recurrencia:

$$
S_t = S_{t-1} + F_{det}(t) - X_t
$$

Donde:

* $S_{t-1}$: Saldo del día anterior.

* $F_{det}(t)$: Flujo neto determinista en el día $t$ (Ingresos programados - Costos Fijos recurrentes).

* $X_t$: Variable aleatoria que representa el gasto de consumo diario.

### 1.2 Modelado Estocástico del Gasto ($X_t$)

Dado que el gasto no puede ser negativo y presenta asimetría positiva (fat tails), se modela utilizando una distribución **Log-Normal**, parametrizada por los momentos del historial transaccional del usuario:

$$
X_t \sim \text{LogNormal}(\mu_{ln}, \sigma_{ln}^2)
$$

Los parámetros de la distribución subyacente se derivan del método de momentos:

$$
\sigma_{ln}^2 = \ln\left(1 + \frac{\text{Var}(X)}{\mathbb{E}[X]^2}\right)
$$

$$
\mu_{ln} = \ln(\mathbb{E}[X]) - \frac{1}{2}\sigma_{ln}^2
$$

### 1.3 Estimación de Probabilidad de Ruina (Monte Carlo)

El sistema ejecuta $N=10,000$ simulaciones vectorizadas para generar el cono de incertidumbre. La probabilidad de ruina $P(R)$ en un horizonte de $T$ días se estima como:

$$
P(R) = \frac{1}{N} \sum_{i=1}^{N} \mathbb{I}\left( \min_{t \in [1, T]} S_t^{(i)} < 0 \right)
$$

Donde $\mathbb{I}$ es la función indicadora que vale 1 si la trayectoria $i$ cruza el umbral de cero en algún punto, y 0 en caso contrario.

## 2. Arquitectura del Sistema

El sistema sigue una arquitectura de microservicios contenerizados orquestada mediante Docker Compose.

| Servicio | Tecnología | Responsabilidad |
|---|---|---|
| **Web (Backend)** | Django 5 + DRF | API REST, Modelado de datos, Autenticación. |
| **Worker** | Celery + PyTorch | Ejecución asíncrona de OCR (`EasyOCR`) y entrenamiento de modelos (`Scikit-Learn`). |
| **Engine** | NumPy | Motor de cálculo vectorial para simulaciones Monte Carlo. |
| **Broker** | Redis 7 | Cola de mensajes para comunicación Web $\leftrightarrow$ Worker. |
| **Database** | PostgreSQL 15 | Persistencia relacional transaccional. |
| **Frontend** | Vue 3 + Vite | PWA, Visualización de datos (Chart.js), Captura de cámara. |

## 3. Pipeline Local

El sistema implementa un pipeline ETL con un modelo de clasificación para la ingesta de datos

1. **Ingesta:** Captura de imagen vía PWA (`<input capture="environment">`).

2. **OCR (Optical Character Recognition):** - Librería: `EasyOCR` (Backend PyTorch).

   * Ejecución: GPU (si disponible) / CPU optimizada. 

3. **NLP & Clasificación:**

   * Limpieza de cadenas y normalización.

   * Modelo: **Random Forest Classifier** sobre vectores **TF-IDF**.

   * *Active Learning:* El modelo se reentrena automáticamente (`python manage.py train_model`) basándose en las correcciones manuales del usuario, cerrando el ciclo de retroalimentación.

## 4. Despliegue e Instalación

### Requisitos

* Docker Engine 20.10+

* Docker Compose v2+

* 4GB RAM (Recomendado para inferencia OCR fluida)

### Inicio Rápido

Para entornos Windows:

```powershell
.\setup.bat
```

Para Linux:

```bash
LEETE README_RUN.md :) 
```

El script de instalación automatiza:

1. Build de imágenes Docker.

2. Despliegue de red `oraculo_net`.

3. Migraciones de base de datos (`python manage.py migrate`).

4. Creación de superusuario por defecto (`admin` / `admin`).

### Endpoints Principales

* **Frontend PWA:** `http://localhost:8080`

* **API REST:** `http://localhost:8000/api/v1/`

* **Panel de Administración:** `http://localhost:8000/admin`

## 5. Mantenimiento y Comandos Útiles

**Ver logs de inferencia en tiempo real:**

```bash
docker-compose logs -f worker
```

**Forzar re-entrenamiento del modelo de clasificación:**

```bash
docker-compose exec web python manage.py train_model
```

**Backup de base de datos:**

```bash
docker-compose exec db pg_dump -U oraculo_user oraculo_db > backup.sql
```