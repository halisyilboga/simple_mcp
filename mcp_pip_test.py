from PrimitiveMCP import PrimitiveMCP

# 1. Sunucuyu ayağa kaldır
mcp = PrimitiveMCP(name="HavaDurumuAgent", version="1.0.0")

# 2. İş fonksiyonunu yaz
def get_weather(city: str):
    # Burada normalde API'ye gidilir
    return f"{city} için hava şu an 22 derece ve güneşli."

# 3. Aracı (Tool) sunucuya kaydet
mcp.register_tool(
    name="get_weather",
    description="Belirtilen şehrin anlık hava durumunu getirir.",
    input_schema={
        "type": "object",
        "properties": {
            "city": {"type": "string", "description": "Şehir adı"}
        },
        "required": ["city"]
    },
    handler_func=get_weather
)

# 4. Dinlemeye başla!
if __name__ == "__main__":
    mcp.run()