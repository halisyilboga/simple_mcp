from server import handle_request
from protocol import JSONRPCMessage

def run_simulation():
    print("--- 🚨 MCP Sunucu Simülasyonu (Adım 8: Araç Çalıştırma) ---")
    
    # 1. El Sıkışma (Initialize)
    init_request = JSONRPCMessage.request(1, "initialize")
    print(f"\n📥 [EL SIKIŞMA] -> {init_request}")
    response = handle_request(init_request)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response}")
    
    # 2. Araç Çalıştırma - BAŞARILI (tools/call)
    call_request = JSONRPCMessage.request(2, "tools/call", {
        "name": "get_product_price",
        "arguments": {"product_name": "Siyah Çay", "market": "Grand Bazaar"}
    })
    print(f"\n📥 [ARAÇ ÇALIŞTIRMA - BAŞARILI] -> {call_request}")
    response = handle_request(call_request)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response}")
    
    # 3. Araç Çalıştırma - HATALI (Fonksiyon Hata Fırlatacak)
    # Sunucu kodunda 'kapalıçarşı' parametresi hata fırlatacak şekilde ayarlandı.
    fail_request = JSONRPCMessage.request(3, "tools/call", {
        "name": "get_product_price",
        "arguments": {"product_name": "Siyah Çay", "market": "kapalıçarşı"}
    })
    print(f"\n📥 [ARAÇ ÇALIŞTIRMA - HATALI (isError: True Bekleniyor)] -> {fail_request}")
    response = handle_request(fail_request)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response}")

if __name__ == "__main__":
    run_simulation()
