import json
import logging
import sys
try:
    from .protocol import (
        JSONRPCMessage,
        PARSE_ERROR,
        INVALID_REQUEST,
        METHOD_NOT_FOUND,
        INVALID_PARAMS
    )
except ImportError:  # doğrudan script olarak çalıştırıldığında (ör. src/simulation.py)
    from protocol import (
        JSONRPCMessage,
        PARSE_ERROR,
        INVALID_REQUEST,
        METHOD_NOT_FOUND,
        INVALID_PARAMS
    )

# ALTIN KURAL: Tüm logları stderr'e yönlendiriyoruz.
logging.basicConfig(
    level=logging.INFO,
    stream=sys.stderr,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class MCPServer:
    def __init__(self, name="mcp-simple-server", version="0.1.0"):
        self.name = name
        self.version = version
        self.is_initialized = False
        self.resources = {}
        self.tools = {}

    def register_tool(self, name: str, description: str, input_schema: dict, handler_func):
        """Dışarıdan bir fonksiyonu sunucuya kaydeder."""
        self.tools[name] = {
            "name": name,
            "description": description,
            "inputSchema": input_schema,
            "handler": handler_func
        }
        logging.info(f"Yeni araç kaydedildi: {name}")

    def handle_message(self, raw_message: str) -> str:
        """Gelen ham mesajı işler."""
        try:
            message = json.loads(raw_message)
        except json.JSONDecodeError:
            logging.error("Parse Error: Gelen veri geçerli bir JSON değil.")
            return JSONRPCMessage.error(None, PARSE_ERROR, "Parse error")

        if not isinstance(message, dict):
            logging.error("Invalid Request: Mesaj bir JSON nesnesi olmalı.")
            return JSONRPCMessage.error(None, INVALID_REQUEST, "Invalid Request")

        msg_id = message.get("id")
        if msg_id is not None and type(msg_id) not in (str, int, float):
            return JSONRPCMessage.error(None, INVALID_REQUEST, "Invalid Request")

        if message.get("jsonrpc") != "2.0":
            return JSONRPCMessage.error(msg_id, INVALID_REQUEST, "Invalid Request")
            
        method = message.get("method")
        params = message.get("params", {})

        if not isinstance(method, str) or not method:
            return JSONRPCMessage.error(msg_id, INVALID_REQUEST, "Method alanı eksik veya geçersiz.")

        if not isinstance(params, dict):
            if "id" not in message:
                return ""
            return JSONRPCMessage.error(msg_id, INVALID_PARAMS, "params bir nesne olmalıdır.")

        # Yönlendirme
        if "id" in message:
            return self._handle_request(msg_id, method, params)
        else:
            self._handle_notification(method, params)
            return ""

    def _handle_request(self, msg_id: int, method: str, params: dict) -> str:
        """İstekleri işler."""
        
        if method == "initialize":
            return self._handle_initialize(msg_id, params)
            
        if not self.is_initialized:
            logging.error(f"Güvenlik Kilidi: '{method}' isteği reddedildi. Sunucu initialize edilmedi!")
            return JSONRPCMessage.error(msg_id, INVALID_REQUEST, "Sunucu henüz initialize edilmedi!")

        # Metot Yönlendirmeleri
        if method == "ping":
            return self._handle_ping(msg_id)
            
        elif method == "resources/list":
            return self._handle_resources_list(msg_id)
            
        elif method == "tools/list":
            return self._handle_tools_list(msg_id)
            
        # --- [ADIM 8: TOOLS ÇALIŞTIRMA] ---
        elif method == "tools/call":
            return self._handle_tools_call(msg_id, params)
        # ----------------------------------
        
        else:
            logging.warning(f"Metot bulunamadı: {method}")
            return JSONRPCMessage.error(msg_id, METHOD_NOT_FOUND, f"Method not found: {method}")

    def _handle_initialize(self, msg_id: int, params: dict) -> str:
        """El sıkışma isteğine cevap üretir."""
        logging.info("İstemci el sıkışma (initialize) başlattı.")
        
        result = {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}, "resources": {}},
            "serverInfo": {"name": self.name, "version": self.version}
        }
        
        self.is_initialized = True
        logging.info("El sıkışma tamamlandı. Sunucu artık komut almaya hazır!")
        
        return JSONRPCMessage.response(msg_id, result)

    def _handle_ping(self, msg_id: int) -> str:
        return JSONRPCMessage.response(msg_id, {})

    def _handle_resources_list(self, msg_id: int) -> str:
        return JSONRPCMessage.response(msg_id, {"resources": []})

    def _handle_tools_list(self, msg_id: int) -> str:
        tools_list = []
        for tool in self.tools.values():
            tools_list.append({
                "name": tool["name"],
                "description": tool["description"],
                "inputSchema": tool["inputSchema"]
            })
        return JSONRPCMessage.response(msg_id, {"tools": tools_list})

    def _handle_tools_call(self, msg_id: int, params: dict) -> str:
        """
        [ADIM 8: ARAÇ ÇALIŞTIRMA]
        Modelin talep ettiği fonksiyonu çalıştırır.
        """
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        
        logging.info(f"Araç çalıştırma isteği: {tool_name} | Parametreler: {arguments}")
        
        if not isinstance(tool_name, str) or not isinstance(arguments, dict):
            return JSONRPCMessage.error(msg_id, INVALID_PARAMS, "Geçersiz araç parametreleri.")
        if tool_name not in self.tools:
            return JSONRPCMessage.error(msg_id, INVALID_PARAMS, f"Araç bulunamadı: {tool_name}")
            
        tool = self.tools[tool_name]
        handler_func = tool["handler"]
        
        try:
            # Fonksiyonu çalıştır
            result = handler_func(**arguments)
            
            # Başarılı Yanıt (isError: False)
            response_result = {
                "content": [
                    {
                        "type": "text",
                        "text": str(result)
                    }
                ],
                "isError": False
            }
            return JSONRPCMessage.response(msg_id, response_result)
            
        except Exception as e:
            logging.error(f"Araç çalışırken hata fırlattı: {e}")
            
            # HATA DURUMU (Self-Healing için isError: True)
            # Protokol kuralı: Fonksiyon çökse bile JSON-RPC hatası dönülmez!
            # Sonuç 'isError: True' olarak dönülür ki model hatayı anlayıp düzeltsin.
            error_result = {
                "content": [
                    {
                        "type": "text",
                        "text": f"Çalıştırma hatası: {str(e)}"
                    }
                ],
                "isError": True
            }
            return JSONRPCMessage.response(msg_id, error_result)

    def _handle_notification(self, method: str, params: dict):
        if method == "notifications/initialized":
            logging.info("İstemci, sunucunun el sıkışmasını onayladı.")

# Simülasyon için örnek fonksiyon ve sunucu kurulumu
def calculate_price(product_name, market):
    if not product_name or not market:
        raise ValueError("Parametreler eksik!")
    if market == "kapalıçarşı":
        raise Exception("Kapalıçarşı şu an kapalı!")
    return f"{market} pazarında {product_name} fiyatı: 150 TL"

_server_instance = MCPServer()
_server_instance.register_tool(
    name="get_product_price",
    description="Fiyat getirir",
    input_schema={
        "type": "object",
        "properties": {
            "product_name": {"type": "string"},
            "market": {"type": "string"}
        },
        "required": ["product_name", "market"]
    },
    handler_func=calculate_price
)

def handle_request(raw_message: str) -> str:
    return _server_instance.handle_message(raw_message)
