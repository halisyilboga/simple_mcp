import json
from protocol import JSONRPCMessage

def handle_request(raw_message: str) -> str:
    """
    Gelen ham JSON-RPC mesajını işler ve uygun yanıtı döner.
    Bu aşamada sadece mesajı ayrıştırıp basit bir yanıt üretiyoruz.
    """
    try:
        message = json.loads(raw_message)
        
        # JSON-RPC 2.0 kontrolü
        if message.get("jsonrpc") != "2.0":
            return JSONRPCMessage.error(None, -32600, "Invalid Request: Sadece JSON-RPC 2.0 desteklenir.")
            
        message_id = message.get("id")
        method = message.get("method")
        
        print(f"[SERVER] Alınan İstek - ID: {message_id}, Metod: {method}")
        
        # Basit metod kontrolü (Mock)
        if method == "ping":
            return JSONRPCMessage.response(message_id, "pong")
        elif method == "initialize":
            return JSONRPCMessage.response(message_id, {
                "protocolVersion": "2024-11-05",
                "capabilities": {
                    "tools": {},
                    "resources": {}
                },
                "serverInfo": {
                    "name": "mcp-simple-server",
                    "version": "0.1.0"
                }
            })
        else:
            return JSONRPCMessage.error(message_id, -32601, f"Method not found: {method}")
            
    except json.JSONDecodeError:
        return JSONRPCMessage.error(None, -32700, "Parse error: Geçersiz JSON formatı.")
    except Exception as e:
        return JSONRPCMessage.error(None, -32603, f"Internal error: {str(e)}")


