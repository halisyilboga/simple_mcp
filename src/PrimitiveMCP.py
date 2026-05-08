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

    def _handle_raw_message(self, raw_message: str):
        """Gelen metni yakalar. Ayrıştırma (Parsing) işlemini Adım 3'te buraya yazacağız."""
        # Şimdilik sadece gelen mesajı logluyoruz
        pass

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

if __name__ == "__main__":
    server = PrimitiveMCP()
    server.run()