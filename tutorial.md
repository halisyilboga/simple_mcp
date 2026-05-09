# 📚 MCP Sunucu Geliştirme: Eğitmen Referans ve Protokol Rehberi (Cheat Sheet)

Bu döküman, eğitimi verirken her adımda "Protokol bizden ne bekliyor?" ve "Mimari kurallar nelerdir?" sorularına hızlıca cevap bulmanız için bir referans (Cheat Sheet) olarak hazırlanmıştır. Kodları ezberlemek yerine, bu dökümandaki JSON yapılarına ve kurallara bakarak kodları canlı olarak inşa edebilirsiniz.

---

## 🎯 Adım 1 & 2: Transport Katmanı ve JSON-RPC Temelleri
**Amaç:** İstemci ile sunucu arasındaki iletişim kanalını kurmak.

* **Kritik Kural 1:** MCP sunucuları `sys.stdin` (okuma) ve `sys.stdout` (yazma) üzerinden haberleşir.
* **Kritik Kural 2:** `print()` fonksiyonu ile ekrana yazdırılan her şey `stdout`'a gideceği için JSON-RPC protokolünü **bozar**. Bu yüzden loglama sadece `sys.stderr` üzerinden yapılmalıdır.
* **Kritik Kural 3:** Her gönderilen JSON mesajının sonuna yeni satır `\n` eklenmeli ve ardından `sys.stdout.flush()` ile tampon (buffer) anında boşaltılmalıdır.

**Örnek JSON-RPC 2.0 Şablonu:**
```json
// İstek (Request)
{"jsonrpc": "2.0", "id": 1, "method": "metot_adi", "params": {}}

// Başarılı Yanıt (Response)
{"jsonrpc": "2.0", "id": 1, "result": {"cevap_verisi": "burada"}}

// Hata Yanıtı (Error)
{"jsonrpc": "2.0", "id": 1, "error": {"code": -32600, "message": "Hata detayı"}}
```

---

## 🎯 Adım 3 & 4: Router ve El Sıkışma (Initialize)
**Amaç:** İstemci bağlandığında kimlik doğrulamasını (handshake) yapmak ve sunucunun yeteneklerini bildirmek.

* **Durum:** Sunucu, `initialize` mesajı alana kadar diğer tüm istekleri reddetmelidir.

**📥 Beklenen İstek:**
```json
{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"clientInfo": {"name": "claude", "version": "1.0"}}}
```

**📤 Dönülmesi Gereken Zorunlu Yanıt:**
```json
{
  "jsonrpc": "2.0", 
  "id": 1, 
  "result": {
    "protocolVersion": "2024-11-05",
    "capabilities": {
      "tools": {},
      "resources": {}
    },
    "serverInfo": {"name": "mcp-server", "version": "0.1.0"}
  }
}
```

---

## 🎯 Adım 5: Canlılık Kontrolü (Ping)
**Amaç:** İstemcinin bağlantının kopup kopmadığını test etmesi.

**📥 Beklenen İstek:** `{"method": "ping", "id": 2}`
**📤 Zorunlu Yanıt:** `{"jsonrpc": "2.0", "id": 2, "result": {}}` *(Result her zaman boş bir obje olmalıdır).*

---

## 🎯 Adım 6: Resources (Kaynaklar / Discovery)
**Amaç:** İstemciye (Modele) okunabilecek statik dosyaların/verilerin listesini vermek ve içeriğini sunmak.

**1. Kaynak Listeleme (`resources/list`)**
* **📥 İstek:** `{"method": "resources/list", "id": 3}`
* **📤 Yanıt:**
```json
"result": {
  "resources": [
    {
      "uri": "file://config.json",
      "name": "Sistem Ayarları",
      "description": "Veritabanı bilgileri"
    }
  ]
}
```

**2. Kaynak Okuma (`resources/read`)**
* **📥 İstek:** `{"method": "resources/read", "id": 4, "params": {"uri": "file://config.json"}}`
* **📤 Yanıt:**
```json
"result": {
  "contents": [
    {
      "uri": "file://config.json",
      "mimeType": "text/plain",
      "text": "dosya içeriği buraya gelecek"
    }
  ]
}
```

---

## 🎯 Adım 7: Tools (Araçlar) Kayıt ve Listeleme
**Amaç:** Modelin "Hangi araçları kullanabilirim?" sorusuna sadece fonksiyonların "şemalarıyla" cevap vermek. Kodu dönmeyiz, şemayı döneriz.

**📥 İstek (`tools/list`):** `{"method": "tools/list", "id": 5}`
**📤 Yanıt:**
```json
"result": {
  "tools": [
    {
      "name": "get_product_price",
      "description": "Fiyat getirir",
      "inputSchema": {
        "type": "object",
        "properties": {"product_name": {"type": "string"}},
        "required": ["product_name"]
      }
    }
  ]
}
```

---

## 🎯 Adım 8: Tools Çalıştırma (Execution)
**Amaç:** Modelin seçtiği aracı, modelden gelen parametrelerle çalıştırmak.

**📥 İstek (`tools/call`):** 
```json
{"method": "tools/call", "id": 6, "params": {"name": "get_product_price", "arguments": {"product_name": "Çay"}}}
```

**📤 Başarılı Yanıt:**
*(Not: Sonuç her zaman `content` dizisi içinde dönülmelidir).*
```json
"result": {
  "content": [
    {"type": "text", "text": "Fiyat: 150 TL"}
  ],
  "isError": false
}
```

**📤 Hatalı Yanıt (Self-Healing Mimarisi):**
*Kritik: Uygulama çökerse JSON-RPC hatası (-32603) dönülmez! Bunun yerine sonuç normalmiş gibi dönülür, sadece `isError: true` bayrağı çekilir ki LLM hatayı okuyup kendini düzeltsin.*
```json
"result": {
  "content": [
    {"type": "text", "text": "Çalıştırma hatası: Bağlantı koptu"}
  ],
  "isError": true
}
```

---

## 🎯 Adım 9 & 10: Hata Yönetimi ve Paketleme
* **Hata Standartları:** Geçersiz JSON (`-32700`), El sıkışmadan istek (`-32600`), Olmayan Metot (`-32601`).
* **Paketleme:** `pyproject.toml` oluşturulur ve `pip install -e .` ile sistemde geliştirme modunda aktif edilir. 
