# MCP Simple SDK Proje Planı ve Yol Haritası

Harika bir hedef! Model Context Protocol (MCP), yapay zeka modelleri ile dış dünyayı (veritabanları, API'ler, yerel dosyalar) standart bir yolla konuşturmak için mükemmel bir mimari. Kendi "primitive SDK"nizi yazmak, arka plandaki JSON-RPC tabanlı iletişimi ve yaşam döngüsünü (lifecycle) tam anlamıyla kavramak için yapılabilecek en iyi egzersizdir.

MCP'nin kalbinde Sunucu (Server) ve İstemci (Client) arasındaki **JSON-RPC 2.0** tabanlı mesajlaşma yatar.

---

## 📁 Proje Yapısı (Adım 1 Hazırlığı)

Adım 1 için gerekli olan temel JSON-RPC yapısını kurmak üzere aşağıdaki dosya yapısı oluşturulmuştur:

```text
mcp_simple/
├── plan.md               # Bu dosya (Yol haritası ve durum)
└── src/
    ├── protocol.py       # JSON-RPC 2.0 mesaj şablonları (Request, Response, vb.)
    └── server.py         # Temel mesaj işleme ve simülasyon mantığı
```

---

## 🗺️ 10 Adımlık Yol Haritası

### Bölüm 1: Temeller ve Taşıyıcı Katman (Transport Katmanı)

* **[Devam Ediyor] Adım 1: MCP Mimarisi ve JSON-RPC Temelleri**
  * MCP'nin Client-Server mantığı nasıl çalışır?
  * İletişim dili olan JSON-RPC 2.0 formatının (Request, Response, Notification) yapısını anlama ve koda dökme.
  * *Durum: `protocol.py` ve `server.py` simülasyonu ile ilk hazırlıklar yapıldı.*

* **Adım 2: Proje İskeleti ve Transport Katmanı (Stdio)**
  * Geliştirme ortamının kurulması.
  * Modelin (Client) sunucumuzla (Server) konuşacağı standart girdi ve çıktı (`stdin` ve `stdout`) kanallarını dinleyen temel döngünün inşası.

* **Adım 3: Mesaj Ayrıştırıcı (Message Parser) Geliştirme**
  * Gelen byte akışlarını (stream) yakalayıp düzgün JSON objelerine çevirme.
  * Kırık veya eksik gelen mesajları yönetmek için bir tampon (buffer) mekanizması kurma.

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

---

## 🚀 Sonraki Adım

Adım 1'deki JSON-RPC yapılarını test etmek için `src/server.py` dosyasını çalıştırabiliriz. Bir sonraki adım (Adım 2), bu yapıyı gerçek `stdin`/`stdout` üzerinden çalışacak hale getirmek olacaktır.