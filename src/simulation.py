from server import handle_request
from protocol import JSONRPCMessage

def run_simulation():
    print("--- 🚨 MCP Sunucu Simülasyonu (Adım 6: Kaynak Yönetimi) ---")
    
    # 1. El Sıkışma (Initialize) - Zorunlu ilk adım
    init_request = JSONRPCMessage.request(1, "initialize", {"clientInfo": {"name": "mock-client"}})
    print(f"\n📥 [EL SIKIŞMA] -> {init_request}")
    response = handle_request(init_request)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response}")
    
    # 2. Kaynakları Listeleme (resources/list)
    list_request = JSONRPCMessage.request(2, "resources/list")
    print(f"\n📥 [KAYNAK LİSTESİ İSTEĞİ] -> {list_request}")
    response = handle_request(list_request)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response}")
    
    # 3. Kaynak Okuma - Başarılı Senaryo (resources/read)
    read_request = JSONRPCMessage.request(3, "resources/read", {"uri": "file://system/config.json"})
    print(f"\n📥 [KAYNAK OKUMA - BAŞARILI] -> {read_request}")
    response = handle_request(read_request)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response}")
    
    # 4. Kaynak Okuma - Hatalı Senaryo (Bulunamayan Kaynak)
    invalid_read = JSONRPCMessage.request(4, "resources/read", {"uri": "file://non/existent.json"})
    print(f"\n📥 [KAYNAK OKUMA - HATALI] -> {invalid_read}")
    response = handle_request(invalid_read)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response}")

if __name__ == "__main__":
    run_simulation()
