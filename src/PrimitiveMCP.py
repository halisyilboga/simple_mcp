import sys
import json
import logging

# ALTIN KURAL: Tüm logları stderr'e yönlendiriyoruz. 
# stdout SADECE model ile JSON-RPC iletişimi için kullanılacak.
logging.basicConfig(
    level=logging.INFO, 
    stream=sys.stderr, 
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# JSON-RPC 2.0 Hata Kodları (Protokol Standartları)
PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INTERNAL_ERROR = -32603
INVALID_PARAMS = -32602

class PrimitiveMCP:
    
    def __init__(self, name="MyFirstMCP"):
        self.name = name

    def run(self):
        """Sunucunun ana yaşam döngüsü. Standart girdiyi sürekli dinler."""
        logging.info(f"[{self.name}] MCP Sunucusu başlatılıyor... Stdio dinleniyor.")
        
        try:
            # sys.stdin üzerinden satır satır gelen veriyi okuyoruz
            for line in sys.stdin:
                line = line.strip()
                if not line:
                    continue
                
                logging.info(f"Gelen mesaj: {line}")
                self._handle_raw_message(line)

        except KeyboardInterrupt:
            logging.info("Sunucu manuel olarak kapatıldı.")
        except Exception as e:
            logging.error(f"Beklenmeyen transport hatası: {e}")

    
    def send_message(self, message: dict):
        """Modele yanıt göndermek için kullanılır."""
        try:
            # MCP, her JSON mesajının sonunda bir satır sonu (\n) bekler
            json_str = json.dumps(message)
            sys.stdout.write(json_str + "\n")
            sys.stdout.flush() # Buffer'ı anında boşaltıp mesajın gitmesini zorluyoruz
            
            logging.info(f"Giden mesaj: {json_str}")
        except Exception as e:
            logging.error(f"Mesaj gönderme hatası: {e}")

    
    def _handle_raw_message(self, raw_message: str):
        """Gelen ham metni ayrıştırır ve ilgili işlemciye yönlendirir."""
        try:
            # 1. Parsing: Metni JSON objesine çevir
            message = json.loads(raw_message)
        except json.JSONDecodeError:
            logging.error("Parse Error: Gelen veri geçerli bir JSON değil.")
            self._send_error(None, PARSE_ERROR, "Parse error")
            return

        # 2. Validation: JSON-RPC 2.0 formatında mı?
        if message.get("jsonrpc") != "2.0":
            logging.error("Invalid Request: 'jsonrpc' versiyonu '2.0' olmalı.")
            self._send_error(message.get("id"), INVALID_REQUEST, "Invalid Request")
            return

        method = message.get("method")
        msg_id = message.get("id")
        params = message.get("params", {})

        if not method:
            self._send_error(msg_id, INVALID_REQUEST, "Method alanı eksik.")
            return

        # 3. Routing (Yönlendirme): Request mi, Notification mı?
        if msg_id is not None:
            # ID varsa bu bir REQUEST'tir (Model bizden bir cevap bekliyor)
            logging.info(f"Request yönlendiriliyor: Metot={method}, ID={msg_id}")
            self._handle_request(msg_id, method, params)
        else:
            # ID yoksa bu bir NOTIFICATION'dır (Sadece bilgi amaçlıdır, cevap dönülmez)
            logging.info(f"Notification yönlendiriliyor: Metot={method}")
            self._handle_notification(method, params)

    def _handle_request(self, msg_id, method, params):
        """Cevap bekleyen istekleri (Requests) işler."""
        # TODO: Adım 4'te buraya "initialize" desteğini ekleyeceğiz.
        
        # Şimdilik desteklemediğimiz her metoda standart hata dönüyoruz.
        self._send_error(msg_id, METHOD_NOT_FOUND, f"Desteklenmeyen metot: {method}")

    def _handle_notification(self, method, params):
        """Cevap beklenmeyen bildirimleri (Notifications) işler."""
        # Protokol gereği bildirimlere cevap dönülmez, hata fırlatılmaz.
        # Örneğin: Model bize "initialized" bildirimini gönderecek.
        pass

    def _send_error(self, msg_id, code, message):
        """İstemciye JSON-RPC standartlarında hata döndürür."""
        error_response = {
            "jsonrpc": "2.0",
            "id": msg_id, # Hatayı hangi isteğe karşılık verdiğimizi belirtmek için
            "error": {
                "code": code,
                "message": message
            }
        }
        self.send_message(error_response)

if __name__ == "__main__":
    server = PrimitiveMCP()
    server.run()