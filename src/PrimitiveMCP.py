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
    
    def __init__(self, name="MyFirstMCP", version="1.0.0"):
        self.name = name
        self.version = version
        # GÜVENLİK KİLİDİ: El sıkışma bitmeden isteklere cevap verme!
        self.is_initialized = False

        # ADIM 6: SDK kullanıcılarının okutmak isteyeceği statik veriler
        # Gerçek bir SDK'da burayı dışarıdan doldurulabilir (dinamik) yapacağız.
        # Protokol gereği kaynakların kimliği bir "URI" olmak zorundadır.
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
        
        # 1. El sıkışma isteği
        if method == "initialize":
            self._handle_initialize(msg_id, params)
            return

        elif not self.is_initialized:
            self._send_error(msg_id, INVALID_REQUEST, "Sunucu henüz initialize edilmedi!")
        
        # --- YENİ EKLENEN YÖNLENDİRMELER (ROUTING) ---
        elif method == "ping":
            self._handle_ping(msg_id)
            
        elif method == "resources/list":
            self._handle_resources_list(msg_id)
            
        elif method == "resources/read":
            self._handle_resources_read(msg_id, params)
        # ---------------------------------------------
        
        else:
            self._send_error(msg_id, METHOD_NOT_FOUND, f"Desteklenmeyen metot: {method}")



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
        
    def _handle_initialize(self, msg_id, params):
        """İstemciye (Modele) sunucunun kimliğini ve yeteneklerini döner."""
        logging.info("İstemci el sıkışma (initialize) başlattı.")
        
        # Protokolün bizden beklediği spesifik 'result' objesi
        response_result = {
            "protocolVersion": "2024-11-05", # MCP'nin güncel versiyonu
            "capabilities": {
                # Şimdilik buralar boş. Adım 6 ve 7'de içini dolduracağız!
                "tools": {},     
                "resources": {}
            },
            "serverInfo": {
                "name": self.name,
                "version": self.version
            }
        }
        
        # Başarılı JSON-RPC Yanıtını (Response) hazırlayıp yolluyoruz
        response = {
            "jsonrpc": "2.0",
            "id": msg_id, # İstemcinin yolladığı ID ile aynı olmalı ki cevabın kime ait olduğunu bilsin
            "result": response_result
        }
        
        self.send_message(response)
        self.is_initialized = True
        logging.info("El sıkışma tamamlandı. Sunucu artık komut almaya hazır!")

    def _handle_notification(self, method, params):
        """Cevap beklenmeyen bildirimleri işler."""
        # İstemci 'initialize' cevabını aldıktan sonra bize "tamamdır anlaştık" 
        # manasında bir 'notifications/initialized' mesajı atar.
        if method == "notifications/initialized":
            logging.info("İstemci, sunucunun el sıkışmasını onayladı.")
        else:
            logging.info(f"Bilinmeyen bildirim alındı: {method}")
    
    def _handle_ping(self, msg_id):
        """Adım 5: Canlılık kontrolüne boş obje ile cevap verir."""
        self.send_message({
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {} # Protokol kuralı: Ping cevabı boş bir obje olmalıdır.
        })

    def _handle_resources_list(self, msg_id):
        """Adım 6: Sunucudaki okunabilir kaynakların listesini döner."""
        resources_list = []
        for uri, data in self.resources.items():
            resources_list.append({
                "uri": uri,
                "name": data["name"],
                "description": data.get("description", "")
            })
            
        self.send_message({
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "resources": resources_list
            }
        })


    def _handle_resources_read(self, msg_id, params):
        """Adım 6: İstenilen spesifik bir kaynağın içeriğini döner."""
        uri = params.get("uri")
        
        if uri in self.resources:
            content = self.resources[uri]["text"]
            self.send_message({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "contents": [
                        {
                            "uri": uri,
                            "mimeType": "text/plain",
                            "text": content
                        }
                    ]
                }
            })
        else:
            # -32602 -> JSON-RPC kuralı: Geçersiz Parametre (Invalid params)
            self._send_error(msg_id, INVALID_PARAMS, f"Kaynak bulunamadı: {uri}")


if __name__ == "__main__":
    server = PrimitiveMCP()
    server.run()