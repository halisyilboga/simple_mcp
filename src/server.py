import json
import logging
import sys
from protocol import (
    JSONRPCMessage, 
    PARSE_ERROR, 
    INVALID_REQUEST, 
    METHOD_NOT_FOUND
)

# ALTIN KURAL: Tüm logları stderr'e yönlendiriyoruz.
logging.basicConfig(
    level=logging.INFO,
    stream=sys.stderr,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class MCPServer:
    """
    [ADIM 4: YAŞAM DÖNGÜSİ - INITIALIZATION]
    Sunucu mantığını ve durumunu (state) yöneten sınıf.
    """
    def __init__(self, name="mcp-simple-server", version="0.1.0"):
        self.name = name
        self.version = version
        
        # [GÜVENLİK KİLİDİ]
        # Protokol gereği, istemci initialize etmeden hiçbir işlem yapılamaz!
        self.is_initialized = False

    def handle_message(self, raw_message: str) -> str:
        """Gelen ham mesajı işler (Trafik Polisi)."""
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
            return "" # Bildirimlere cevap dönülmez

    def _handle_request(self, msg_id: int, method: str, params: dict) -> str:
        """İstekleri işler."""
        
        # 1. KURAL: El sıkışma isteği gelirse işle
        if method == "initialize":
            return self._handle_initialize(msg_id, params)
            
        # 2. KURAL: El sıkışma bitmeden başka istek gelirse REDDET!
        if not self.is_initialized:
            logging.error(f"Güvenlik Kilidi: '{method}' isteği reddedildi. Sunucu initialize edilmedi!")
            return JSONRPCMessage.error(msg_id, INVALID_REQUEST, "Sunucu henüz initialize edilmedi!")

        # 3. KURAL: Diğer metodlar
        if method == "ping":
            return JSONRPCMessage.response(msg_id, "pong")
        else:
            logging.warning(f"Metot bulunamadı: {method}")
            return JSONRPCMessage.error(msg_id, METHOD_NOT_FOUND, f"Method not found: {method}")

    def _handle_initialize(self, msg_id: int, params: dict) -> str:
        """El sıkışma isteğine cevap üretir."""
        logging.info("İstemci el sıkışma (initialize) başlattı.")
        
        # Sunucunun kimliği ve yetenekleri
        result = {
            "protocolVersion": "2024-11-05",
            "capabilities": {
                "tools": {},
                "resources": {}
            },
            "serverInfo": {
                "name": self.name,
                "version": self.version
            }
        }
        
        # Durumu güncelle: Artık initialize edildik!
        self.is_initialized = True
        logging.info("El sıkışma tamamlandı. Sunucu artık komut almaya hazır!")
        
        return JSONRPCMessage.response(msg_id, result)

    def _handle_notification(self, method: str, params: dict):
        """Bildirimleri işler."""
        if method == "notifications/initialized":
            logging.info("İstemci, sunucunun el sıkışmasını onayladı. Artık tam anlamıyla bağlıyız.")
        else:
            logging.info(f"Bildirim alındı: {method}")

# Simülasyon için handle_request fonksiyonunu dışarıya açıyoruz
_server_instance = MCPServer()
def handle_request(raw_message: str) -> str:
    return _server_instance.handle_message(raw_message)
