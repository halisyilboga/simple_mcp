import json
import logging
import sys
from protocol import (
    JSONRPCMessage, 
    PARSE_ERROR, 
    INVALID_REQUEST, 
    METHOD_NOT_FOUND
)

# ALTIN KURAL: Sunucu içindeki tüm logları stderr'e yönlendiriyoruz.
# Böylece stdout sadece saf JSON-RPC mesajları için temiz kalır.
logging.basicConfig(
    level=logging.INFO,
    stream=sys.stderr,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def handle_request(raw_message: str) -> str:
    """
    [ADIM 3: TRAFİK POLİSİ / ROUTER]
    Gelen ham metni alır, doğrular ve ilgili yere yönlendirir.
    """
    try:
        # 1. Aşama: Ayrıştırma (Parsing)
        # Gelen string'i JSON objesine çeviriyoruz.
        message = json.loads(raw_message)
        
    except json.JSONDecodeError:
        logging.error("Parse Error: Gelen veri geçerli bir JSON değil.")
        return JSONRPCMessage.error(None, PARSE_ERROR, "Parse error: Geçersiz JSON formatı.")

    # 2. Aşama: Doğrulama (Validation)
    # JSON-RPC 2.0 standardına uygun mu?
    if message.get("jsonrpc") != "2.0":
        logging.error("Invalid Request: 'jsonrpc' versiyonu '2.0' olmalı.")
        return JSONRPCMessage.error(None, INVALID_REQUEST, "Invalid Request: Sadece JSON-RPC 2.0 desteklenir.")
        
    message_id = message.get("id")
    method = message.get("method")
    
    if not method:
        logging.error("Invalid Request: 'method' alanı eksik.")
        return JSONRPCMessage.error(message_id, INVALID_REQUEST, "Method alanı eksik.")

    # 3. Aşama: Yönlendirme (Routing - Trafik Polisi)
    # Mesajın ID'si var mı?
    if message_id is not None:
        # ID VARSA: Bu bir REQUEST'tir (Model cevap bekliyor).
        logging.info(f"🚨 [ROUTER] İstek (Request) yönlendiriliyor -> Metot: {method}, ID: {message_id}")
        return _handle_real_request(message_id, method, message.get("params", {}))
    else:
        # ID YOKSA: Bu bir NOTIFICATION'dır (Model sadece bilgi veriyor).
        logging.info(f"📢 [ROUTER] Bildirim (Notification) yakalandı -> Metot: {method}")
        _handle_real_notification(method, message.get("params", {}))
        return "" # Bildirimlere cevap dönülmez!

def _handle_real_request(msg_id: int, method: str, params: dict) -> str:
    """İstekleri işleyen alt birim."""
    # Simüle edilmiş metodlar
    if method == "ping":
        return JSONRPCMessage.response(msg_id, "pong")
    elif method == "initialize":
        return JSONRPCMessage.response(msg_id, {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}, "resources": {}},
            "serverInfo": {"name": "mcp-simple-server", "version": "0.1.0"}
        })
    else:
        logging.warning(f"Metot bulunamadı: {method}")
        return JSONRPCMessage.error(msg_id, METHOD_NOT_FOUND, f"Method not found: {method}")

def _handle_real_notification(method: str, params: dict):
    """Bildirimleri işleyen alt birim."""
    if method == "notifications/initialized":
        logging.info("Model el sıkışmayı tamamladığını bildirdi.")
    else:
        logging.info(f"Bilinmeyen bildirim: {method}")
