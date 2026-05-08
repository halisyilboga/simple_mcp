import json
import logging
import sys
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

        # [ADIM 6: RESOURCES]
        self.resources = {
            "file://system/config.json": {
                "name": "Sistem Konfigürasyonu",
                "description": "Veritabanı ve API ayarları",
                "text": '{"db_host": "localhost", "timeout": 30}'
            }
        }
        
        # [ADIM 7: TOOLS KAYIT SÖZLÜĞÜ]
        # Kaydedilen araçları burada saklayacağız.
        self.tools = {}

    # SDK Kullanıcıları için Metot
    def register_tool(self, name: str, description: str, input_schema: dict, handler_func):
        """
        [ADIM 7: ARAÇ KAYIT MEKANİZMASI]
        Dışarıdan bir fonksiyonu sunucuya kaydeder.
        """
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

        if message.get("jsonrpc") != "2.0":
            return JSONRPCMessage.error(message.get("id"), INVALID_REQUEST, "Invalid Request")
            
        method = message.get("method")
        msg_id = message.get("id")
        params = message.get("params", {})

        if not method:
            return JSONRPCMessage.error(msg_id, INVALID_REQUEST, "Method alanı eksik.")

        # Yönlendirme
        if msg_id is not None:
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
            
        elif method == "resources/read":
            return self._handle_resources_read(msg_id, params)
            
        # --- [ADIM 7: TOOLS LISTELEME] ---
        elif method == "tools/list":
            return self._handle_tools_list(msg_id)
        # ----------------------------------
        
        else:
            logging.warning(f"Metot bulunamadı: {method}")
            return JSONRPCMessage.error(msg_id, METHOD_NOT_FOUND, f"Method not found: {method}")

    def _handle_initialize(self, msg_id: int, params: dict) -> str:
        """El sıkışma isteğine cevap üretir."""
        logging.info("İstemci el sıkışma (initialize) başlattı.")
        
        result = {
            "protocolVersion": "2024-11-05",
            "capabilities": {
                "tools": {},
                "resources": {}
            },
            "serverInfo": {"name": self.name, "version": self.version}
        }
        
        self.is_initialized = True
        logging.info("El sıkışma tamamlandı. Sunucu artık komut almaya hazır!")
        
        return JSONRPCMessage.response(msg_id, result)

    def _handle_ping(self, msg_id: int) -> str:
        logging.info(f"Ping isteği alındı. ID: {msg_id}")
        return JSONRPCMessage.response(msg_id, {})

    def _handle_resources_list(self, msg_id: int) -> str:
        resources_list = []
        for uri, data in self.resources.items():
            resources_list.append({
                "uri": uri,
                "name": data["name"],
                "description": data.get("description", "")
            })
        return JSONRPCMessage.response(msg_id, {"resources": resources_list})

    def _handle_resources_read(self, msg_id: int, params: dict) -> str:
        uri = params.get("uri")
        if uri in self.resources:
            content = self.resources[uri]["text"]
            result = {
                "contents": [{"uri": uri, "mimeType": "text/plain", "text": content}]
            }
            return JSONRPCMessage.response(msg_id, result)
        else:
            return JSONRPCMessage.error(msg_id, INVALID_PARAMS, f"Kaynak bulunamadı: {uri}")

    def _handle_tools_list(self, msg_id: int) -> str:
        """
        [ADIM 7: ARAÇLARI LİSTELEME]
        İstemciye sadece araçların şemalarını döneriz.
        """
        logging.info("Araç listesi isteniyor.")
        
        tools_list = []
        for tool in self.tools.values():
            tools_list.append({
                "name": tool["name"],
                "description": tool["description"],
                "inputSchema": tool["inputSchema"]
            })
            
        # Protokol kuralı: Dönen obje içinde 'tools' listesi olmalıdır.
        return JSONRPCMessage.response(msg_id, {"tools": tools_list})

    def _handle_notification(self, method: str, params: dict):
        if method == "notifications/initialized":
            logging.info("İstemci, sunucunun el sıkışmasını onayladı.")
        else:
            logging.info(f"Bildirim alındı: {method}")

# Simülasyon için örnek bir fonksiyon ve sunucu örneği
def mock_calculate_price(product_name, market):
    return f"{market} pazarında {product_name} fiyatı: 150 TL"

_server_instance = MCPServer()
# Simülasyon başlarken bir araç kaydedelim
_server_instance.register_tool(
    name="get_product_price",
    description="Verilen bir ürünün belirtilen marketteki güncel fiyatını getirir.",
    input_schema={
        "type": "object",
        "properties": {
            "product_name": {"type": "string", "description": "Ürünün adı"},
            "market": {"type": "string", "description": "Marketin adı"}
        },
        "required": ["product_name", "market"]
    },
    handler_func=mock_calculate_price
)

def handle_request(raw_message: str) -> str:
    return _server_instance.handle_message(raw_message)
