# Trader Coin - Multi-Forecast Trading Algorithm

Sistema completo de trading algorítmico con arquitectura modular, backend FastAPI y frontend Streamlit. Diseñado para un algoritmo de trading multi-forecast + estadístico con interfaz tipo "trading terminal corporativo".

## 🏗️ Arquitectura

El proyecto está organizado en una arquitectura modular limpia:

```
trader/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── api/                    # API routes
│   │   ├── market_data.py
│   │   ├── forecast.py
│   │   ├── statistics.py
│   │   ├── trading.py
│   │   ├── system.py
│   │   └── models.py
│   ├── services/               # Business logic
│   │   ├── market_data_service.py
│   │   ├── forecast_service.py
│   │   ├── stats_service.py
│   │   ├── decision_engine.py
│   │   ├── execution_service.py
│   │   ├── state_manager.py
│   │   └── config_manager.py
│   └── core/                   # Core utilities
│       ├── ingest.py
│       ├── logger.py
│       └── utils.py
├── frontend/
│   ├── app.py                  # Streamlit main app
│   ├── components/             # Reusable UI components
│   │   ├── metrics.py
│   │   └── charts.py
│   └── sections/               # Page sections
│       ├── dashboard.py
│       ├── trading.py
│       ├── statistics.py
│       ├── config.py
│       ├── forecast.py
│       └── system.py
├── models/                     # ML model storage
├── config/                     # Configuration files
│   └── config.json
├── data/                       # Data storage
└── logs/                       # Application logs
```

## 🚀 Instalación

### Prerequisitos

- Python 3.8+
- pip o conda

### Pasos de instalación

1. **Clonar o navegar al proyecto:**
```bash
cd trader
```

2. **Crear entorno virtual (recomendado):**
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

## 🎯 Uso

### Iniciar Backend (FastAPI)

En una terminal:

```bash
cd trader
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

El backend estará disponible en: `http://localhost:8000`

- API Docs: `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/health`

### Iniciar Frontend (Streamlit)

En otra terminal:

```bash
cd trader
streamlit run frontend/app.py
```

El frontend estará disponible en: `http://localhost:8501`

## 📊 Funcionalidades

### 1. Dashboard
- Métricas principales del sistema
- Estado del sistema (ON/OFF)
- Última señal del algoritmo
- Forecasts consolidados (Fast 15m/1h, Slow 4h/1D)
- Estadísticas de mercado (ATR, volatilidad, Z-score)
- PnL total y capital disponible

### 2. Trading Engine
- Generación de señales en tiempo real
- Apertura/cierre de posiciones
- Gestión de órdenes (Long/Short)
- Visualización de posiciones activas y cerradas
- Recomendaciones del algoritmo

### 3. Estadísticas
- Indicadores cuantitativos en tiempo real
- ATR (Average True Range)
- Volatilidad estimada
- Z-score
- Residuales
- Probabilidad de reversión
- Validación estadística

### 4. Configuraciones
- Control del sistema (ON/OFF/PANIC)
- Modo de trading (Manual/Auto)
- Parámetros del bot (tamaño base, riesgo máximo, límite pérdida diaria)
- Configuración de credenciales Binance
- Controles de emergencia (Kill Switch, Panic Mode)

### 5. Forecast Models
- Gestión de modelos de predicción
- Subida de modelos (.pkl, .onnx)
- Estado de cada modelo
- Precisión histórica
- Horizonte de predicción
- Forecasts en tiempo real

### 6. Sistema (Power / Panic)
- Controles de encendido/apagado
- Modo de pánico
- Kill switch (cierre inmediato de todas las posiciones)
- Estado de conexiones
- Información del sistema

## 🔌 API Endpoints

### Market Data
- `GET /market-data/klines/{interval}` - Obtener velas
- `GET /market-data/price` - Precio actual
- `GET /market-data/orderbook` - Order book
- `GET /market-data/trades` - Trades recientes

### Forecast
- `GET /forecast/15m` - Forecast 15 minutos
- `GET /forecast/1h` - Forecast 1 hora
- `GET /forecast/4h` - Forecast 4 horas
- `GET /forecast/1d` - Forecast 1 día
- `GET /forecast/all` - Todos los forecasts
- `POST /forecast/models/upload/{interval}` - Subir modelo

### Statistics
- `GET /statistics/all` - Todas las estadísticas
- `GET /statistics/atr` - ATR
- `GET /statistics/volatility` - Volatilidad
- `GET /statistics/zscore` - Z-score

### Trading
- `POST /trading/signal` - Generar señal
- `POST /trading/open/long` - Abrir posición long
- `POST /trading/open/short` - Abrir posición short
- `POST /trading/close/{position_id}` - Cerrar posición
- `POST /trading/kill-switch` - Kill switch
- `GET /trading/positions` - Obtener posiciones

### System
- `GET /system/state` - Estado del sistema
- `POST /system/status` - Actualizar estado
- `POST /system/mode` - Actualizar modo
- `GET /system/config` - Configuración
- `POST /system/config` - Actualizar configuración
- `POST /system/panic` - Modo pánico

### WebSockets
- `ws://localhost:8000/ws/price` - Stream de precios
- `ws://localhost:8000/ws/state` - Stream de estado

## 🧠 Algoritmo de Trading

El algoritmo implementa un sistema multi-forecast con capas estadísticas:

### 1. Forecast Engine - Grupo Rápido (High-Frequency Tactical Layer)
- **Forecast 15m → horizonte 4**: Tendencias inmediatas (próximas 4 velas)
- **Forecast 1h → horizonte 4**: Filtro táctico superior
- **Fusión Rápida**: Alta confianza si ambos modelos apuntan en la misma dirección

### 2. Forecast Engine - Grupo Lento (Strategic Macro Layer)
- **Forecast 4h → horizonte 6**: Sentimiento direccional (próximas 24h)
- **Forecast 1D → horizonte 7**: Régimen de mercado semanal
- **Fusión Lenta**: Tamaño normal si coinciden, reducido si divergen

### 3. Capa Estadística (Risk Filter + Entry Validator)
- **Z-Score / Mean Reversion**: Evitar entradas en picos extremos
- **Volatility-Gate**: Reducir tamaño o no operar si volatilidad > umbral
- **Regresión / Desviación Residual**: Validar coherencia del forecast

### 4. Motor de Decisión
- **Señal Final**: `f(Fast_15m, Fast_1h, Slow_4h, Slow_1D, Estadística)`
- **Tamaño de Posición**: 
  - Fast + Slow alineados → 1.0x
  - Solo Fast → 0.5x
  - Divergencia → 0.25x o cero

### 5. Ejecución
- Envío de órdenes (limit/market según liquidez)
- Slippage-check
- Gestión dinámica de riesgo (SL/TP adaptativos)

### 6. Monitoreo & Feedback
- Guardar predicciones vs resultados reales
- Reentreno automático si no convergen

## ⚙️ Configuración

El archivo `config/config.json` contiene todas las configuraciones:

```json
{
  "trading": {
    "symbol": "LTCUSDT",
    "base_size": 1.0,
    "max_risk": 0.02,
    "daily_loss_limit": 0.05,
    "auto_trading": false,
    "demo_mode": true
  },
  "forecast": {
    "fast_15m_horizon": 4,
    "fast_1h_horizon": 4,
    "slow_4h_horizon": 6,
    "slow_1d_horizon": 7,
    "ensemble_weights": {...},
    "thresholds": {...}
  },
  "binance": {
    "api_key": "",
    "api_secret": "",
    "testnet": true
  }
}
```

## 🎨 Diseño del Frontend

El frontend está diseñado como un "trading terminal corporativo":

- **Sidebar de navegación** con secciones principales
- **Métricas en tarjetas** con colores tipo semáforo
- **Gráficas en tiempo real** con Plotly
- **Tablas interactivas** para posiciones e indicadores
- **Controles de configuración** integrados
- **Modo demo** para pruebas sin riesgo

### Colores y Estilos
- Texto en fondos no negros: **negro** (según preferencia del usuario)
- Botones: fondo **blanco** por defecto
- Estado del sistema: verde (ON), rojo (OFF), amarillo (PANIC)
- Señales: verde (bull), rojo (bear), gris (neutral)

## 🔒 Seguridad

- **Modo demo** por defecto (no conecta a Binance real)
- Credenciales almacenadas en configuración (no en código)
- Validación de credenciales antes de usar
- Kill switch y panic mode para emergencias

## 📝 Desarrollo

### Estructura de Servicios

Los servicios siguen el patrón de responsabilidad única:

- **MarketDataService**: Gestión de datos de mercado
- **ForecastService**: Modelos y predicciones
- **StatsService**: Análisis estadístico
- **DecisionEngine**: Generación de señales
- **ExecutionService**: Ejecución de órdenes
- **StateManager**: Estado global
- **ConfigManager**: Configuración

### Logging

Los logs se guardan en `trader/logs/` con formato:
```
YYYY-MM-DD HH:MM:SS - module - LEVEL - message
```

## 🐛 Solución de Problemas

### Backend no responde
1. Verificar que uvicorn esté ejecutándose
2. Revisar logs en `trader/logs/`
3. Verificar puerto 8000 disponible

### Frontend no conecta
1. Verificar que backend esté en `http://localhost:8000`
2. Revisar conexión en sidebar del frontend
3. Verificar CORS en backend

### Errores de modelos
1. Verificar que los modelos estén en formato .pkl o .onnx
2. Revisar estructura de los datos de entrada
3. Usar modelos dummy para pruebas

## 📚 Próximos Pasos

- [ ] Integración real con Binance API
- [ ] Implementación de modelos ML reales
- [ ] Backtesting framework
- [ ] Optimización de hiperparámetros
- [ ] Dashboard de analytics avanzado
- [ ] Alertas y notificaciones
- [ ] Exportación de reportes

## 📄 Licencia

Este proyecto es de uso educativo y de desarrollo. Use bajo su propio riesgo.

## 👥 Contribuciones

Las contribuciones son bienvenidas. Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request

---

**Trader Coin v1.0.0** - Multi-forecast trading algorithm

