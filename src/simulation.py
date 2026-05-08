from server import handle_request
from protocol import JSONRPCMessage

def run_simulation():
    print("--- 🚨 MCP Sunucu Simülasyonu (Adım 4: El Sıkışma & Güvenlik Kilidi) ---")
    
    # 1. Güvenlik Kilidi Testi: Initialize edilmeden ping atalım
    ping_request = JSONRPCMessage.request(1, "ping")
    print(f"\n📥 [KİLİT TESTİ - ÖNCEDEN PİNG] -> {ping_request}")
    response = handle_request(ping_request)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response} (Hata dönmeli)")
    
    # 2. El Sıkışma (Initialize) İsteği
    init_request = JSONRPCMessage.request(2, "initialize", {"clientInfo": {"name": "mock-client"}})
    print(f"\n📥 [EL SIKIŞMA BAŞLIYOR] -> {init_request}")
    response = handle_request(init_request)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response} (Başarılı dönmeli)")
    
    # 3. Onay Bildirimi (notifications/initialized)
    notification = JSONRPCMessage.notification("notifications/initialized")
    print(f"\n📥 [ONAY BİLDİRİMİ] -> {notification}")
    response = handle_request(notification)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response} (Boş olmalı)")
    
    # 4. Başarılı İşlem: Initialize edildikten sonra ping atalım
    ping_request2 = JSONRPCMessage.request(3, "ping")
    print(f"\n📥 [İŞLEM TESTİ - SONRADAN PİNG] -> {ping_request2}")
    response = handle_request(ping_request2)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response} (Başarılı dönmeli)")

if __name__ == "__main__":
    run_simulation()
