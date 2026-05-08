# MCP Simple SDK Proje Planı ve Yol Haritası

Bu dosya, projenin gelişim adımlarını ve yol haritasını takip etmek için kullanılır. Detaylı eğitim anlatımları ve protokol açıklamaları `readme.md` dosyasına taşınmıştır.

---

## 📁 Güncel Proje Yapısı

```text
mcp_simple/
├── plan.md               # Yol haritası ve adımlar (Bu dosya)
├── readme.md             # Eğitim rehberi ve detaylı anlatımlar
└── src/
    ├── protocol.py       # JSON-RPC 2.0 mesaj şablonları
    ├── server.py         # İlk simülasyon sunucusu
    ├── simulation.py     # Simülasyon çalıştırma scripti
    └── PrimitiveMCP.py   # Adım 2 ve 3'ün uygulandığı asıl sunucu sınıfı
```

---

## 🗺️ 10 Adımlık Yol Haritası

### Bölüm 1: Temeller ve Taşıyıcı Katman (Transport Katmanı)

* **[Tamamlandı] Adım 1: MCP Mimarisi ve JSON-RPC Temelleri**
  * *Başarılanlar: `protocol.py` ile JSON-RPC mesaj yapıları kuruldu.*

* **[Tamamlandı] Adım 2: Proje İskeleti ve Transport Katmanı (Stdio)**
  * *Başarılanlar: `PrimitiveMCP.py` içinde `sys.stdin` ve `sys.stdout` döngüsü kuruldu.*

* **[Tamamlandı] Adım 3: Mesaj Ayrıştırıcı (Message Parser) Geliştirme**
  * *Başarılanlar: Gelen mesajların JSON olarak ayrıştırılması, doğrulanması ve Request/Notification olarak yönlendirilmesi yapıldı.*

### Bölüm 2: Yaşam Döngüsü ve Yetenekler (Lifecycle & Capabilities)

* **Adım 4: "Initialization" (El Sıkışma) Evresi**
  * İstemciden gelen `initialize` isteğini karşılama.
  * Sunucumuzun yeteneklerini (Hangi özellikleri destekliyoruz? Tools? Resources?) belirten protokol sözleşmesini (handshake) geri döndürme.

* **Adım 5: "Ping" ve Canlılık Kontrolü**
  * Bağlantının kopmadığından emin olmak için `ping` isteklerine cevap veren basit router mekanizmasının eklenmesi.

### Bölüm 3: Özellikleri Entegre Etme (Tools & Resources)

* **Adım 6: "Resources" (Kaynaklar) Okuma Katmanı**
  * Uygulamanın statik veya dinamik verileri (dosyalar, loglar vb.) modelin okuyabilmesi için `resources/list` ve `resources/read` endpoint'lerinin inşası.

* **Adım 7: "Tools" (Araçlar) Kayıt Mekanizması**
  * SDK kullanıcısının kendi özel fonksiyonlarını (örneğin: veritabanı sorgusu, API çağrısı) sunucuya kaydedebileceği (register) bir yapı tasarımı.
  * `tools/list` isteğine dinamik olarak bu araçların şemalarıyla cevap verme.

* **Adım 8: "Tools" Çalıştırma (Execution) ve Yanıt Döndürme**
  * Modelden gelen `tools/call` isteğini yakalama.
  * İlgili fonksiyonu bulup çalıştırma ve sonucu (başarılı veya hata durumuyla) modele standart MCP formatında geri iletme.

### Bölüm 4: Paketleme ve Dağıtım (SDK'ya Dönüşüm)

* **Adım 9: Hata Yönetimi (Error Handling) ve Standartlaştırma**
  * Bilinmeyen istekler, hatalı parametreler veya çöken fonksiyonlar için JSON-RPC hata standartlarına (Error Codes) uygun yanıtlar üreten bir katman ekleme.

* **Adım 10: SDK'yı Sınıflandırma ve Dışa Aktarma (Publishing)**
  * Tüm yazdığımız spagetti/temel kodu temiz bir `MCPServer` sınıfı (veya yapısı) altında toplama.
  * Kullanıcıların sadece `server.addTool(...)` diyerek kolayca kendi araçlarını ekleyebileceği nihai paketi oluşturma.