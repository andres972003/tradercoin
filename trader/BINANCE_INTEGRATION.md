# Integración con Binance - Guía Completa

## 📋 Requisitos para Conectar con Binance

### 1. **Librería Python para Binance API**

Necesitas instalar una de estas librerías:

**Opción A: `python-binance` (Recomendado)**
```bash
pip install python-binance
```

**Opción B: `ccxt` (Multi-exchange)**
```bash
pip install ccxt
```

**Opción C: `binance-connector` (Oficial de Binance)**
```bash
pip install binance-connector
```

### 2. **Credenciales de API Binance**

Necesitas obtener de tu cuenta de Binance:

#### **Para Binance Spot (Producción):**
1. Ve a https://www.binance.com/en/my/settings/api-management
2. Crea una nueva API Key
3. Guarda:
   - **API Key**: `tu_api_key_aqui`
   - **API Secret**: `tu_api_secret_aqui`

#### **Para Binance Testnet (Pruebas - RECOMENDADO):**
1. Ve a https://testnet.binance.vision/
2. Regístrate con un email de prueba
3. Crea API Key desde el dashboard
4. Obtendrás credenciales de prueba sin riesgo

⚠️ **IMPORTANTE**: 
- Usa **Testnet** para desarrollo y pruebas
- Nunca compartas tus credenciales
- Activa solo los permisos necesarios (Read Info, Enable Trading)
- No actives "Enable Withdrawals" a menos que sea absolutamente necesario

### 3. **Configuración en el Sistema**

Las credenciales se guardan en `trader/config/config.json`:

```json
{
  "binance": {
    "api_key": "tu_api_key_aqui",
    "api_secret": "tu_api_secret_aqui",
    "testnet": true  // true para testnet, false para producción
  },
  "trading": {
    "demo_mode": false  // Cambiar a false para usar Binance real
  }
}
```

### 4. **Permisos Requeridos en la API Key**

Asegúrate de que tu API Key tenga estos permisos:
- ✅ **Read Info** - Para obtener datos de mercado
- ✅ **Enable Trading** - Para ejecutar órdenes
- ❌ **Enable Withdrawals** - NO activar (seguridad)

### 5. **Actualizar requirements.txt**

Agrega la librería al archivo `trader/requirements.txt`:

```txt
# Binance API
python-binance==1.0.19
# O alternativamente:
# ccxt==4.2.0
# binance-connector==3.6.0
```

### 6. **Implementación Necesaria**

#### **Archivo: `trader/backend/core/ingest.py`**

Necesitas implementar los siguientes métodos con la API real de Binance:

1. **`fetch_klines()`** - Obtener velas/candlesticks
2. **`fetch_orderbook()`** - Obtener libro de órdenes
3. **`fetch_trades()`** - Obtener trades recientes
4. **`stream_price_updates()`** - WebSocket para precios en tiempo real

#### **Archivo: `trader/backend/services/execution_service.py`**

Necesitas implementar:

1. **`open_long()`** - Abrir posición long real
2. **`open_short()`** - Abrir posición short real
3. **`close_position()`** - Cerrar posición real
4. **`update_sl_tp()`** - Actualizar stop loss/take profit real
5. **`check_stop_losses()`** - Verificar stop losses ejecutados

#### **Archivo: `trader/backend/services/config_manager.py`**

Necesitas implementar:

1. **`validate_binance_credentials()`** - Validación real de credenciales

## 🔧 Ejemplo de Implementación con python-binance

### Instalación:
```bash
pip install python-binance
```

### Código de ejemplo para `ingest.py`:

```python
from binance.client import Client
from binance.websockets import BinanceSocketManager
import asyncio

class DataIngester:
    def __init__(self, symbol: str = "LTCUSDT", api_key: str = None, api_secret: str = None, testnet: bool = True):
        self.symbol = symbol
        self.api_key = api_key
        self.api_secret = api_secret
        self.testnet = testnet
        
        # Inicializar cliente Binance
        if api_key and api_secret:
            if testnet:
                # Binance Testnet
                self.client = Client(
                    api_key=api_key,
                    api_secret=api_secret,
                    testnet=True
                )
            else:
                # Binance Production
                self.client = Client(
                    api_key=api_key,
                    api_secret=api_secret
                )
            self.demo_mode = False
        else:
            self.demo_mode = True
    
    async def fetch_klines(self, interval: str, limit: int = 500, start_time=None, end_time=None):
        """Fetch klines from Binance."""
        if self.demo_mode:
            return self._generate_demo_klines(interval, limit)
        
        # Mapear intervalos a formato Binance
        interval_map = {
            "15m": Client.KLINE_INTERVAL_15MINUTE,
            "1h": Client.KLINE_INTERVAL_1HOUR,
            "4h": Client.KLINE_INTERVAL_4HOUR,
            "1d": Client.KLINE_INTERVAL_1DAY
        }
        
        binance_interval = interval_map.get(interval, Client.KLINE_INTERVAL_15MINUTE)
        
        try:
            # Convertir datetime a timestamp si es necesario
            start_str = None
            end_str = None
            if start_time:
                start_str = int(start_time.timestamp() * 1000)
            if end_time:
                end_str = int(end_time.timestamp() * 1000)
            
            # Obtener klines de Binance
            klines = self.client.get_klines(
                symbol=self.symbol,
                interval=binance_interval,
                limit=limit,
                startTime=start_str,
                endTime=end_str
            )
            
            # Convertir formato Binance a nuestro formato
            result = []
            for k in klines:
                result.append({
                    "timestamp": datetime.fromtimestamp(k[0] / 1000).isoformat(),
                    "open": float(k[1]),
                    "high": float(k[2]),
                    "low": float(k[3]),
                    "close": float(k[4]),
                    "volume": float(k[5]),
                    "interval": interval
                })
            
            return result
            
        except Exception as e:
            logger.error(f"Error fetching klines from Binance: {e}")
            # Fallback a demo en caso de error
            return self._generate_demo_klines(interval, limit)
    
    async def fetch_orderbook(self, limit: int = 20):
        """Fetch orderbook from Binance."""
        if self.demo_mode:
            return self._generate_demo_orderbook(limit)
        
        try:
            order_book = self.client.get_order_book(symbol=self.symbol, limit=limit)
            
            bids = [{"price": float(b[0]), "quantity": float(b[1])} for b in order_book["bids"]]
            asks = [{"price": float(a[0]), "quantity": float(a[1])} for a in order_book["asks"]]
            
            return {
                "bids": bids,
                "asks": asks,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error fetching orderbook from Binance: {e}")
            return self._generate_demo_orderbook(limit)
    
    async def fetch_trades(self, limit: int = 100):
        """Fetch recent trades from Binance."""
        if self.demo_mode:
            return self._generate_demo_trades(limit)
        
        try:
            trades = self.client.get_recent_trades(symbol=self.symbol, limit=limit)
            
            result = []
            for t in trades:
                result.append({
                    "id": t["id"],
                    "price": float(t["price"]),
                    "quantity": float(t["qty"]),
                    "time": datetime.fromtimestamp(t["time"] / 1000).isoformat(),
                    "is_buyer_maker": t["isBuyerMaker"]
                })
            
            return result
        except Exception as e:
            logger.error(f"Error fetching trades from Binance: {e}")
            return self._generate_demo_trades(limit)
```

### Código de ejemplo para `execution_service.py`:

```python
from binance.client import Client
from binance.enums import *

class ExecutionService:
    def __init__(self, ...):
        # ... código existente ...
        self.client = None
        self._init_binance_client()
    
    def _init_binance_client(self):
        """Initialize Binance client."""
        binance_config = self.config_manager.get_binance_config()
        api_key = binance_config.get("api_key")
        api_secret = binance_config.get("api_secret")
        testnet = binance_config.get("testnet", True)
        
        if api_key and api_secret:
            if testnet:
                self.client = Client(api_key=api_key, api_secret=api_secret, testnet=True)
            else:
                self.client = Client(api_key=api_key, api_secret=api_secret)
    
    async def open_long(self, size: float, entry_price: Optional[float] = None, ...):
        """Open long position on Binance."""
        if not self.client:
            return {"success": False, "error": "Binance client not initialized"}
        
        try:
            # Obtener precio actual si no se especifica
            if entry_price is None:
                ticker = self.client.get_symbol_ticker(symbol="LTCUSDT")
                entry_price = float(ticker["price"])
            
            # Crear orden de mercado para comprar
            order = self.client.create_order(
                symbol="LTCUSDT",
                side=SIDE_BUY,
                type=ORDER_TYPE_MARKET,
                quantity=size
            )
            
            # Procesar respuesta de la orden...
            position_id = order["orderId"]
            
            return {
                "success": True,
                "position_id": str(position_id),
                "position": {
                    "type": "long",
                    "size": size,
                    "entry_price": entry_price,
                    # ...
                }
            }
        except Exception as e:
            logger.error(f"Error opening long position: {e}")
            return {"success": False, "error": str(e)}
```

## 🚨 Seguridad y Mejores Prácticas

1. **NUNCA commitees credenciales al repositorio**
   - Usa variables de entorno o archivos `.env` en `.gitignore`
   - Considera usar un gestor de secretos

2. **Usa Testnet para desarrollo**
   - Siempre prueba primero en Binance Testnet
   - Valida todo antes de usar producción

3. **Limita permisos de API Key**
   - Solo activa los permisos necesarios
   - No actives "Enable Withdrawals"

4. **Implementa rate limiting**
   - Binance tiene límites de requests por minuto
   - Implementa cache y throttling

5. **Manejo de errores robusto**
   - Valida todas las respuestas
   - Implementa reintentos con backoff exponencial
   - Logs detallados para debugging

## 📝 Checklist de Implementación

- [ ] Instalar librería de Binance (`python-binance`, `ccxt`, o `binance-connector`)
- [ ] Obtener credenciales de API (Testnet recomendado)
- [ ] Configurar credenciales en `config.json` o variables de entorno
- [ ] Implementar `fetch_klines()` en `ingest.py`
- [ ] Implementar `fetch_orderbook()` en `ingest.py`
- [ ] Implementar `fetch_trades()` en `ingest.py`
- [ ] Implementar `stream_price_updates()` con WebSocket
- [ ] Implementar `open_long()` en `execution_service.py`
- [ ] Implementar `open_short()` en `execution_service.py`
- [ ] Implementar `close_position()` en `execution_service.py`
- [ ] Implementar `update_sl_tp()` en `execution_service.py`
- [ ] Implementar `validate_binance_credentials()` en `config_manager.py`
- [ ] Actualizar `demo_mode` a `False` cuando esté listo
- [ ] Probar en Testnet primero
- [ ] Validar manejo de errores y edge cases
- [ ] Implementar rate limiting y cache

## 🔗 Enlaces Útiles

- **Binance API Docs**: https://binance-docs.github.io/apidocs/spot/en/
- **Binance Testnet**: https://testnet.binance.vision/
- **python-binance Docs**: https://python-binance.readthedocs.io/
- **ccxt Docs**: https://docs.ccxt.com/

## ⚠️ Aviso Legal

Este software es solo para fines educativos. El trading con criptomonedas conlleva riesgos significativos. Siempre usa testnet para pruebas y nunca operes con más capital del que puedas permitirte perder.


