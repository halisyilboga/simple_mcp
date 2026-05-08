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

        # [ADIM 6: KAYNAKLAR (RESOURCES)]
        # Sunucunun dış dünyaya (ve dolayısıyla modele) açtığı statik veya dinamik veriler.
        # Protokol kuralı: Her kaynağın benzersiz bir URI'si olmalıdır.
        self.resources = {
            "file://system/config.json": {
                "name": "Sistem Konfigürasyonu",
                "description": "Veritabanı ve API ayarları",
                "text": '{"db_host": "localhost", "timeout": 30}'
            },
            "file://logs/latest.log": {
                "name": "Güncel Sistem Logları",
                "description": "Son 1 saate ait sistem hataları",
                "text": "[ERROR] Solr bağlantısı koptu. Yeniden deneniyor..."
            }
        }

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
        
        # 1. El sıkışma isteği
        if method == "initialize":
            return self._handle_initialize(msg_id, params)
            
        # 2. Güvenlik Kilidi
        if not self.is_initialized:
            logging.error(f"Güvenlik Kilidi: '{method}' isteği reddedildi. Sunucu initialize edilmedi!")
            return JSONRPCMessage.error(msg_id, INVALID_REQUEST, "Sunucu henüz initialize edilmedi!")

        # 3. Metot Yönlendirmeleri
        if method == "ping":
            return self._handle_ping(msg_id)
            
        # --- [ADIM 6: RESOURCES ENDPOINT'LERİ] ---
        elif method == "resources/list":
            return self._handle_resources_list(msg_id)
            
        elif method == "resources/read":
            return self._handle_resources_read(msg_id, params)
        # ------------------------------------------
        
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
                "resources": {} # İleride buraya kaynak desteğimiz olduğunu yazacağız
            },
            "serverInfo": {"name": self.name, "version": self.version}
        }
        
        self.is_initialized = True
        logging.info("El sıkışma tamamlandı. Sunucu artık komut almaya hazır!")
        
        return JSONRPCMessage.response(msg_id, result)

    def _handle_ping(self, msg_id: int) -> str:
        """Adım 5: Ping ve Canlılık Kontrolü"""
        logging.info(f"Ping isteği alındı. ID: {msg_id}")
        return JSONRPCMessage.response(msg_id, {})

    def _handle_resources_list(self, msg_id: int) -> str:
        """
        [ADIM 6: KAYNAKLARI LİSTELEME]
        Modelin sunucuda hangi veriler olduğunu keşfetmesini sağlar.
        """
        logging.info("Kaynak listesi isteniyor.")
        
        resources_list = []
        for uri, data in self.resources.items():
            resources_list.append({
                "uri": uri,
                "name": data["name"],
                "description": data.get("description", "")
            })
            
        # Protokol kuralı: Dönen obje içinde 'resources' listesi olmalıdır.
        return JSONRPCMessage.response(msg_id, {"resources": resources_list})

    def _handle_resources_read(self, msg_id: int, params: dict) -> str:
        """
        [ADIM 6: KAYNAK OKUMA]
        Modelin spesifik bir kaynağın içeriğini okumasını sağlar.
        """
        uri = params.get("uri")
        logging.info(f"Kaynak okuma isteği: {uri}")
        
        if not uri:
            return JSONRPCMessage.error(msg_id, INVALID_PARAMS, "URI parametresi eksik.")
            
        if uri in self.resources:
            content = self.resources[uri]["text"]
            
            # Protokol kuralı: İçerik 'contents' listesi içinde dönmelidir.
            # Her içerik objesi uri, mimeType ve (text veya blob) içermelidir.
            result = {
                "contents": [
                    {
                        "uri": uri,
                        "mimeType": "text/plain",
                        "text": content
                    }
                ]
            }
            return JSONRPCMessage.response(msg_id, result)
        else:
            logging.warning(f"Kaynak bulunamadı: {uri}")
            return JSONRPCMessage.error(msg_id, INVALID_PARAMS, f"Kaynak bulunamadı: {uri}")

    def _handle_notification(self, method: str, params: dict):
        """Bildirimleri işler."""
        if method == "notifications/initialized":
            logging.info("İstemci, sunucunun el sıkışmasını onayladı.")
        else:
            logging.info(f"Bildirim alındı: {method}")

# Simülasyon için handle_request fonksiyonunu dışarıya açıyoruz
_server_instance = MCPServer()
def handle_request(raw_message: str) -> str:
    return _server_instance.handle_message(raw_message)
