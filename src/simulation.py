from server import handle_request
from protocol import JSONRPCMessage

def run_simulation():
    print("--- 🚨 MCP Sunucu Simülasyonu (Adım 3: Trafik Polisi) ---")
    
    # 1. İstek (Request) Örneği: ID içerir, cevap dönülmelidir.
    init_request = JSONRPCMessage.request(1, "initialize", {"clientInfo": {"name": "mock-client"}})
    print(f"\n📥 [İSTEK GELİYOR] -> {init_request}")
    response = handle_request(init_request)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response}")
    
    # 2. Bildirim (Notification) Örneği: ID içermez, cevap dönülmez!
    notification = JSONRPCMessage.notification("notifications/initialized")
    print(f"\n📥 [BİLDİRİM GELİYOR] -> {notification}")
    response = handle_request(notification)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response} (Boş olmalı çünkü bildirim)")
    
    # 3. Hata Senaryosu 1: Bilinmeyen Metot
    unknown_request = JSONRPCMessage.request(2, "bilinmeyen_metot")
    print(f"\n📥 [HATA SENARYOSU - BİLİNMEYEN METOT] -> {unknown_request}")
    response = handle_request(unknown_request)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response}")
    
    # 4. Hata Senaryosu 2: Geçersiz JSON
    invalid_json = '{"jsonrpc": "2.0", "method": "test", "id": 3' # Süslü parantez eksik
    print(f"\n📥 [HATA SENARYOSU - GEÇERSİZ JSON] -> {invalid_json}")
    response = handle_request(invalid_json)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response}")

if __name__ == "__main__":
    run_simulation()
