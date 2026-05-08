from server import handle_request
from protocol import JSONRPCMessage

def run_simulation():
    print("--- 🚨 MCP Sunucu Simülasyonu (Adım 7: Araç Listeleme) ---")
    
    # 1. El Sıkışma (Initialize)
    init_request = JSONRPCMessage.request(1, "initialize", {"clientInfo": {"name": "mock-client"}})
    print(f"\n📥 [EL SIKIŞMA] -> {init_request}")
    response = handle_request(init_request)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response}")
    
    # 2. Araçları Listeleme (tools/list)
    list_request = JSONRPCMessage.request(2, "tools/list")
    print(f"\n📥 [ARAÇ LİSTESİ İSTEĞİ] -> {list_request}")
    response = handle_request(list_request)
    print(f"📤 [SUNUCUDAN CEVAP] -> {response}")

if __name__ == "__main__":
    run_simulation()
