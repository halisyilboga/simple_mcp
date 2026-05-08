import json
from typing import Any, Optional, Dict

# JSON-RPC 2.0 Standart Hata Kodları
PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603

class JSONRPCMessage:
    """JSON-RPC 2.0 temel mesaj yapısı."""
    @staticmethod
    def request(message_id: int, method: str, params: Optional[Dict[str, Any]] = None) -> str:
        """Bir istek (Request) mesajı oluşturur."""
        msg = {
            "jsonrpc": "2.0",
            "id": message_id,
            "method": method
        }
        if params is not None:
            msg["params"] = params
        return json.dumps(msg)

    @staticmethod
    def response(message_id: int, result: Any) -> str:
        """Başarılı bir yanıt (Response) mesajı oluşturur."""
        return json.dumps({
            "jsonrpc": "2.0",
            "id": message_id,
            "result": result
        })

    @staticmethod
    def error(message_id: Optional[int], code: int, message: str, data: Optional[Any] = None) -> str:
        """Hata (Error) mesajı oluşturur."""
        err = {
            "code": code,
            "message": message
        }
        if data is not None:
            err["data"] = data
            
        return json.dumps({
            "jsonrpc": "2.0",
            "id": message_id,
            "error": err
        })

    @staticmethod
    def notification(method: str, params: Optional[Dict[str, Any]] = None) -> str:
        """Bildirim (Notification) mesajı oluşturur (id içermez)."""
        msg = {
            "jsonrpc": "2.0",
            "method": method
        }
        if params is not None:
            msg["params"] = params
        return json.dumps(msg)
