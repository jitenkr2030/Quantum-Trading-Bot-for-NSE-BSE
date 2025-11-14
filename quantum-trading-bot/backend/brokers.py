"""
Broker Integration Module
Support for Zerodha Kite API, Upstox API, and other brokers
"""

from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from enum import Enum
import requests
import hashlib
import logging
from dataclasses import dataclass

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BrokerType(Enum):
    """Supported brokers"""
    ZERODHA = "zerodha"
    UPSTOX = "upstox"
    ANGEL_BROKING = "angel_broking"
    FIVEPAISA = "5paisa"


class OrderType(Enum):
    """Order types"""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    SL = "SL"  # Stop Loss
    SL_M = "SL-M"  # Stop Loss Market


class TransactionType(Enum):
    """Transaction types"""
    BUY = "BUY"
    SELL = "SELL"


class Exchange(Enum):
    """Exchange types"""
    NSE = "NSE"
    BSE = "BSE"
    NFO = "NFO"  # NSE Futures & Options
    BFO = "BFO"  # BSE Futures & Options


@dataclass
class OrderRequest:
    """Order request data structure"""
    symbol: str
    exchange: str
    transaction_type: str
    order_type: str
    quantity: int
    price: Optional[float] = None
    trigger_price: Optional[float] = None
    product: str = "MIS"  # MIS, CNC, NRML
    validity: str = "DAY"


@dataclass
class Position:
    """Position data structure"""
    symbol: str
    exchange: str
    quantity: int
    average_price: float
    last_price: float
    pnl: float
    pnl_percentage: float


@dataclass
class Quote:
    """Market quote data structure"""
    symbol: str
    exchange: str
    last_price: float
    open: float
    high: float
    low: float
    close: float
    volume: int
    timestamp: datetime


class BrokerInterface:
    """Base broker interface"""
    
    def authenticate(self, api_key: str, api_secret: str, *args, **kwargs) -> bool:
        """Authenticate with broker API"""
        raise NotImplementedError
    
    def place_order(self, order: OrderRequest) -> Dict:
        """Place order"""
        raise NotImplementedError
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel order"""
        raise NotImplementedError
    
    def get_orders(self) -> List[Dict]:
        """Get all orders"""
        raise NotImplementedError
    
    def get_positions(self) -> List[Position]:
        """Get current positions"""
        raise NotImplementedError
    
    def get_holdings(self) -> List[Dict]:
        """Get holdings"""
        raise NotImplementedError
    
    def get_quote(self, symbol: str, exchange: str) -> Quote:
        """Get market quote"""
        raise NotImplementedError
    
    def get_historical_data(
        self,
        symbol: str,
        exchange: str,
        start_date: datetime,
        end_date: datetime,
        interval: str = "day"
    ) -> List[Dict]:
        """Get historical data"""
        raise NotImplementedError


class ZerodhaKite(BrokerInterface):
    """Zerodha Kite API integration"""
    
    BASE_URL = "https://api.kite.trade"
    LOGIN_URL = "https://kite.zerodha.com/connect/login"
    
    def __init__(self, api_key: str, api_secret: str, access_token: Optional[str] = None):
        self.api_key = api_key
        self.api_secret = api_secret
        self.access_token = access_token
        self.session = requests.Session()
        
        if self.access_token:
            self.session.headers.update({
                "X-Kite-Version": "3",
                "Authorization": f"token {self.api_key}:{self.access_token}"
            })
    
    def generate_session(self, request_token: str) -> Dict:
        """Generate session from request token"""
        checksum = hashlib.sha256(
            (self.api_key + request_token + self.api_secret).encode()
        ).hexdigest()
        
        response = self.session.post(
            f"{self.BASE_URL}/session/token",
            data={
                "api_key": self.api_key,
                "request_token": request_token,
                "checksum": checksum
            }
        )
        
        data = response.json()
        if data.get("status") == "success":
            self.access_token = data["data"]["access_token"]
            self.session.headers.update({
                "X-Kite-Version": "3",
                "Authorization": f"token {self.api_key}:{self.access_token}"
            })
            return data["data"]
        else:
            raise Exception(f"Authentication failed: {data.get('message')}")
    
    def authenticate(self, api_key: str, api_secret: str, request_token: str) -> bool:
        """Authenticate with Zerodha"""
        try:
            self.generate_session(request_token)
            logger.info("✅ Zerodha authentication successful")
            return True
        except Exception as e:
            logger.error(f"❌ Zerodha authentication failed: {e}")
            return False
    
    def place_order(self, order: OrderRequest) -> Dict:
        """Place order on Zerodha"""
        payload = {
            "tradingsymbol": order.symbol,
            "exchange": order.exchange,
            "transaction_type": order.transaction_type,
            "order_type": order.order_type,
            "quantity": order.quantity,
            "product": order.product,
            "validity": order.validity
        }
        
        if order.price:
            payload["price"] = order.price
        
        if order.trigger_price:
            payload["trigger_price"] = order.trigger_price
        
        try:
            response = self.session.post(
                f"{self.BASE_URL}/orders/regular",
                data=payload
            )
            
            data = response.json()
            if data.get("status") == "success":
                logger.info(f"✅ Order placed: {data['data']['order_id']}")
                return data["data"]
            else:
                logger.error(f"❌ Order placement failed: {data.get('message')}")
                return {"error": data.get("message")}
        
        except Exception as e:
            logger.error(f"❌ Order placement error: {e}")
            return {"error": str(e)}
    
    def cancel_order(self, order_id: str, variety: str = "regular") -> bool:
        """Cancel order"""
        try:
            response = self.session.delete(
                f"{self.BASE_URL}/orders/{variety}/{order_id}"
            )
            
            data = response.json()
            if data.get("status") == "success":
                logger.info(f"✅ Order cancelled: {order_id}")
                return True
            else:
                logger.error(f"❌ Order cancellation failed: {data.get('message')}")
                return False
        
        except Exception as e:
            logger.error(f"❌ Order cancellation error: {e}")
            return False
    
    def get_orders(self) -> List[Dict]:
        """Get all orders"""
        try:
            response = self.session.get(f"{self.BASE_URL}/orders")
            data = response.json()
            
            if data.get("status") == "success":
                return data["data"]
            else:
                return []
        
        except Exception as e:
            logger.error(f"❌ Error fetching orders: {e}")
            return []
    
    def get_positions(self) -> List[Position]:
        """Get current positions"""
        try:
            response = self.session.get(f"{self.BASE_URL}/portfolio/positions")
            data = response.json()
            
            if data.get("status") == "success":
                positions = []
                for pos in data["data"]["net"]:
                    positions.append(Position(
                        symbol=pos["tradingsymbol"],
                        exchange=pos["exchange"],
                        quantity=pos["quantity"],
                        average_price=pos["average_price"],
                        last_price=pos["last_price"],
                        pnl=pos["pnl"],
                        pnl_percentage=(pos["pnl"] / pos["value"]) * 100 if pos["value"] != 0 else 0
                    ))
                return positions
            else:
                return []
        
        except Exception as e:
            logger.error(f"❌ Error fetching positions: {e}")
            return []
    
    def get_holdings(self) -> List[Dict]:
        """Get holdings"""
        try:
            response = self.session.get(f"{self.BASE_URL}/portfolio/holdings")
            data = response.json()
            
            if data.get("status") == "success":
                return data["data"]
            else:
                return []
        
        except Exception as e:
            logger.error(f"❌ Error fetching holdings: {e}")
            return []
    
    def get_quote(self, symbol: str, exchange: str) -> Optional[Quote]:
        """Get market quote"""
        try:
            instrument = f"{exchange}:{symbol}"
            response = self.session.get(
                f"{self.BASE_URL}/quote",
                params={"i": instrument}
            )
            
            data = response.json()
            if data.get("status") == "success":
                quote_data = data["data"][instrument]
                return Quote(
                    symbol=symbol,
                    exchange=exchange,
                    last_price=quote_data["last_price"],
                    open=quote_data["ohlc"]["open"],
                    high=quote_data["ohlc"]["high"],
                    low=quote_data["ohlc"]["low"],
                    close=quote_data["ohlc"]["close"],
                    volume=quote_data["volume"],
                    timestamp=datetime.now()
                )
            else:
                return None
        
        except Exception as e:
            logger.error(f"❌ Error fetching quote: {e}")
            return None
    
    def get_historical_data(
        self,
        symbol: str,
        exchange: str,
        start_date: datetime,
        end_date: datetime,
        interval: str = "day"
    ) -> List[Dict]:
        """Get historical data"""
        try:
            # Get instrument token (you need to implement instrument lookup)
            # For demo, using placeholder
            instrument_token = "123456"  # Replace with actual token
            
            response = self.session.get(
                f"{self.BASE_URL}/instruments/historical/{instrument_token}/{interval}",
                params={
                    "from": start_date.strftime("%Y-%m-%d"),
                    "to": end_date.strftime("%Y-%m-%d")
                }
            )
            
            data = response.json()
            if data.get("status") == "success":
                return data["data"]["candles"]
            else:
                return []
        
        except Exception as e:
            logger.error(f"❌ Error fetching historical data: {e}")
            return []


class UpstoxAPI(BrokerInterface):
    """Upstox API integration"""
    
    BASE_URL = "https://api.upstox.com/v2"
    
    def __init__(self, api_key: str, api_secret: str, access_token: Optional[str] = None):
        self.api_key = api_key
        self.api_secret = api_secret
        self.access_token = access_token
        self.session = requests.Session()
        
        if self.access_token:
            self.session.headers.update({
                "Authorization": f"Bearer {self.access_token}",
                "Accept": "application/json"
            })
    
    def authenticate(self, api_key: str, api_secret: str, authorization_code: str) -> bool:
        """Authenticate with Upstox"""
        try:
            response = self.session.post(
                f"{self.BASE_URL}/login/authorization/token",
                data={
                    "code": authorization_code,
                    "client_id": api_key,
                    "client_secret": api_secret,
                    "grant_type": "authorization_code"
                }
            )
            
            data = response.json()
            if data.get("status") == "success":
                self.access_token = data["data"]["access_token"]
                self.session.headers.update({
                    "Authorization": f"Bearer {self.access_token}",
                    "Accept": "application/json"
                })
                logger.info("✅ Upstox authentication successful")
                return True
            else:
                logger.error(f"❌ Upstox authentication failed: {data.get('message')}")
                return False
        
        except Exception as e:
            logger.error(f"❌ Upstox authentication error: {e}")
            return False
    
    def place_order(self, order: OrderRequest) -> Dict:
        """Place order on Upstox"""
        payload = {
            "instrument_token": order.symbol,  # Need to convert symbol to token
            "exchange": order.exchange,
            "transaction_type": order.transaction_type,
            "order_type": order.order_type,
            "quantity": order.quantity,
            "product": order.product,
            "validity": order.validity
        }
        
        if order.price:
            payload["price"] = order.price
        
        if order.trigger_price:
            payload["trigger_price"] = order.trigger_price
        
        try:
            response = self.session.post(
                f"{self.BASE_URL}/order/place",
                json=payload
            )
            
            data = response.json()
            if data.get("status") == "success":
                logger.info(f"✅ Upstox order placed: {data['data']['order_id']}")
                return data["data"]
            else:
                logger.error(f"❌ Upstox order placement failed: {data.get('message')}")
                return {"error": data.get("message")}
        
        except Exception as e:
            logger.error(f"❌ Upstox order placement error: {e}")
            return {"error": str(e)}
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel order"""
        try:
            response = self.session.delete(
                f"{self.BASE_URL}/order/cancel",
                params={"order_id": order_id}
            )
            
            data = response.json()
            return data.get("status") == "success"
        
        except Exception as e:
            logger.error(f"❌ Upstox order cancellation error: {e}")
            return False
    
    def get_orders(self) -> List[Dict]:
        """Get all orders"""
        try:
            response = self.session.get(f"{self.BASE_URL}/order/retrieve-all")
            data = response.json()
            return data.get("data", []) if data.get("status") == "success" else []
        except Exception as e:
            logger.error(f"❌ Error fetching Upstox orders: {e}")
            return []
    
    def get_positions(self) -> List[Position]:
        """Get current positions"""
        try:
            response = self.session.get(f"{self.BASE_URL}/portfolio/short-term-positions")
            data = response.json()
            
            if data.get("status") == "success":
                positions = []
                for pos in data["data"]:
                    positions.append(Position(
                        symbol=pos["tradingsymbol"],
                        exchange=pos["exchange"],
                        quantity=pos["quantity"],
                        average_price=pos["average_price"],
                        last_price=pos["last_price"],
                        pnl=pos["pnl"],
                        pnl_percentage=(pos["pnl"] / (pos["average_price"] * abs(pos["quantity"]))) * 100
                    ))
                return positions
            else:
                return []
        except Exception as e:
            logger.error(f"❌ Error fetching Upstox positions: {e}")
            return []
    
    def get_holdings(self) -> List[Dict]:
        """Get holdings"""
        try:
            response = self.session.get(f"{self.BASE_URL}/portfolio/long-term-holdings")
            data = response.json()
            return data.get("data", []) if data.get("status") == "success" else []
        except Exception as e:
            logger.error(f"❌ Error fetching Upstox holdings: {e}")
            return []
    
    def get_quote(self, symbol: str, exchange: str) -> Optional[Quote]:
        """Get market quote"""
        try:
            instrument = f"{exchange}:{symbol}"
            response = self.session.get(
                f"{self.BASE_URL}/market-quote/quotes",
                params={"instrument_key": instrument}
            )
            
            data = response.json()
            if data.get("status") == "success":
                quote_data = data["data"][instrument]
                return Quote(
                    symbol=symbol,
                    exchange=exchange,
                    last_price=quote_data["last_price"],
                    open=quote_data["ohlc"]["open"],
                    high=quote_data["ohlc"]["high"],
                    low=quote_data["ohlc"]["low"],
                    close=quote_data["ohlc"]["close"],
                    volume=quote_data["volume"],
                    timestamp=datetime.now()
                )
            return None
        except Exception as e:
            logger.error(f"❌ Error fetching Upstox quote: {e}")
            return None
    
    def get_historical_data(
        self,
        symbol: str,
        exchange: str,
        start_date: datetime,
        end_date: datetime,
        interval: str = "day"
    ) -> List[Dict]:
        """Get historical data"""
        try:
            instrument = f"{exchange}:{symbol}"
            response = self.session.get(
                f"{self.BASE_URL}/historical-candle/{interval}/{instrument}/{end_date.strftime('%Y-%m-%d')}/{start_date.strftime('%Y-%m-%d')}"
            )
            
            data = response.json()
            return data.get("data", {}).get("candles", []) if data.get("status") == "success" else []
        except Exception as e:
            logger.error(f"❌ Error fetching Upstox historical data: {e}")
            return []


class BrokerFactory:
    """Factory for creating broker instances"""
    
    @staticmethod
    def create_broker(
        broker_type: BrokerType,
        api_key: str,
        api_secret: str,
        access_token: Optional[str] = None
    ) -> BrokerInterface:
        """Create broker instance"""
        if broker_type == BrokerType.ZERODHA:
            return ZerodhaKite(api_key, api_secret, access_token)
        elif broker_type == BrokerType.UPSTOX:
            return UpstoxAPI(api_key, api_secret, access_token)
        else:
            raise ValueError(f"Unsupported broker: {broker_type}")


if __name__ == "__main__":
    # Demo usage
    print("🔌 Broker Integration Module")
    print("\nSupported Brokers:")
    for broker in BrokerType:
        print(f"  - {broker.value}")
    
    # Example: Create Zerodha instance
    # zerodha = BrokerFactory.create_broker(
    #     BrokerType.ZERODHA,
    #     api_key="your_api_key",
    #     api_secret="your_api_secret"
    # )
