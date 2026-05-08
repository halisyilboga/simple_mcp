from server import handle_request
from protocol import JSONRPCMessage

def run_simulation():
    print("--- MCP Sunucu Simülasyonu ---")
    
    # 1. Initialize İsteği
    init_request = JSONRPCMessage.request(1, "initialize", {"clientInfo": {"name": "mock-client"}})
    print(f"\n[CLIENT -> SERVER]: {init_request}")
    response = handle_request(init_request)
    print(f"[SERVER -> CLIENT]: {response}")
    
    # 2. Ping İsteği
    ping_request = JSONRPCMessage.request(2, "ping")
    print(f"\n[CLIENT -> SERVER]: {ping_request}")
    response = handle_request(ping_request)
    print(f"[SERVER -> CLIENT]: {response}")
    
    # 3. Bilinmeyen Metod
    unknown_request = JSONRPCMessage.request(3, "unknown_method")
    print(f"\n[CLIENT -> SERVER]: {unknown_request}")
    response = handle_request(unknown_request)
    print(f"[SERVER -> CLIENT]: {response}")

if __name__ == "__main__":
    run_simulation()
