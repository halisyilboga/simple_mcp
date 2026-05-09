# MCP (Model Context Protocol) Sıfırdan SDK Yapımı - Eğitim Rehberi

Bu proje, Model Context Protocol (MCP) mantığını en temel seviyede kavramak ve kendi "primitive" SDK'nızı yazmak için hazırlanmış adım adım bir eğitim serisidir.

---

## 🎓 Bu Projeyi Nasıl Takip Etmelisiniz?

Bu eğitimde sıfırdan bir MCP sunucusu inşa ediyoruz. Her adımda yeni bir kavram öğrenip bunu koda döküyoruz. Eğitimi takip ederken şu kurallara ve yöntemlere dikkat etmelisiniz:

### ⚠️ Altın Kural (Çok Kritik!)
Sunucumuz (Server) sadece `sys.stdin` üzerinden okuma yapacak ve `sys.stdout` üzerinden modele JSON dönecektir. Eğer kodunuzun herhangi bir yerinde normal `print()` kullanarak ekrana log basarsanız, modelin JSON okuyucusu bozulur ve sistem çöker! Bu yüzden tüm loglar `sys.stderr` üzerinden akmalıdır.

---

## 🧠 Bölüm 1: JSON-RPC 2.0 Nedir? (Detaylı Anlatım)

RPC (Remote Procedure Call - Uzaktan Yordam Çağrısı), bir bilgisayardaki programın, sanki kendi içindeki bir fonksiyonu çağırıyormuş gibi, ağ veya başka bir kanal üzerinden başka bir bilgisayardaki fonksiyonu çalıştırmasıdır.
JSON-RPC ise bu işlemin veri formatı olarak çok hafif ve okuması kolay olan JSON'ı kullanan versiyonudur.

REST mimarisinden en büyük farkı şudur: REST'te "Kaynaklar" (Resources - URL'ler) ve "Eylemler" (GET, POST, PUT) vardır. JSON-RPC'de ise sadece "Metotlar" (Fonksiyonlar) vardır. Tamamen eylem odaklıdır.

JSON-RPC 2.0 spesifikasyonunda sadece 4 temel mesaj tipi bulunur. Eğitimi verirken bu 4 yapıyı göstermen konuyu tamamen çözecektir:

### 1. İstemciden Sunucuya: İstek (Request)
İstemci (bizim senaryomuzda LLM), sunucudan bir fonksiyonu çalıştırmasını ister ve kesinlikle bir cevap bekler. Cevapları eşleştirebilmek için bir `id` yollar.

```json
{
  "jsonrpc": "2.0",       // Her zaman sabit
  "method": "subtract",   // Çağrılacak fonksiyonun adı
  "params": [42, 23],     // Fonksiyona gidecek parametreler (Liste veya Obje olabilir)
  "id": 1                 // Bu isteğin takip numarası (ÇOK KRİTİK)
}
```

### 2. Sunucudan İstemciye: Başarılı Yanıt (Success Response)
Sunucu işlemi yapar ve sonucu döner. Dikkat et, method adı artık yoktur, sadece istekteki `id` ve `result` vardır.

```json
{
  "jsonrpc": "2.0",
  "result": 19,           // İşlemin sonucu
  "id": 1                 // İstemcinin yolladığı takip numarası
}
```

### 3. Sunucudan İstemciye: Hata Yanıtı (Error Response)
Eğer fonksiyon çökerse veya bulunamazsa `result` yerine `error` döneriz.

```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32601,
    "message": "Method not found"
  },
  "id": 1
}
```

### 4. İstemciden Sunucuya (veya tam tersi): Bildirim (Notification)
Bu bir "Ateşle ve Unut" (Fire and Forget) mesajıdır. `id` yoktur. Karşı taraf bunu alır ama asla cevap (Response) veya Hata (Error) dönmez.

```json
{
  "jsonrpc": "2.0",
  "method": "update_progress",
  "params": {"percent": 50}
  // DİKKAT: id alanı yok!
}
```

Neden MCP bunu kullanıyor? Çok hafif, taşıma katmanından (HTTP, Stdio, WebSocket) tamamen bağımsız ve LLM'lerin JSON üretme/okuma konusundaki mükemmel yeteneğiyle birebir uyuşuyor.

---

## ⏱️ Bölüm 2: Git ile Adım Adım İlerleme (Zaman Makinesi)

Projeyi bir eğitim serisine dönüştürdüğünüze göre Git kullanmak şart. Şu anki kodu (Taşıyıcı katman ve Parser iskeleti) `step_1` olarak mühürleyelim.

Terminali aç ve proje klasöründe şu komutları sırasıyla çalıştır:

### 1. Önce değişiklikleri kalıcı hale getir (Commit):
Eğer henüz projede Git'i başlatmadıysan (sadece ilk sefer için):
```bash
git init
```
Dosyaları ekle ve commit'le:
```bash
git add .
git commit -m "feat: mcp iskeleti ve stdio transport katmani eklendi"
```

### 2. Tag (Etiket) Oluştur:
Şu anki commit'in üzerine kalıcı bir "step_1" etiketi yapıştırıyoruz:
```bash
git tag step_1
```
*(Eğer tag'lerin listesini görmek istersen terminale sadece `git tag` yazabilirsin).*

### 3. Gelecekte Bu Tag'e Nasıl Geri Döneceksin (Zaman Yolculuğu):
Diyelim ki 5. adıma geldiniz ama 1. adımın kodunu incelemek istiyorsunuz. Şu komutu yazmanız yeterli:
```bash
git checkout step_1
```
**Önemli Not:** Bu komutu yazınca Git sana "Detached HEAD" durumundasın diye bir uyarı verecektir. Korkma! Bu, "Şu an geçmişi sadece okuyabilirsin (Read-Only), yeni commit atarsan kaybolur" demektir. Zaten amacımız da sadece geçmişi incelemek.

### 4. Tekrar Günümüze (Trenin En Önüne) Nasıl Döneceksin?
Eski koda bakmayı bitirdin ve eğitime kaldığın yerden devam etmek istiyorsun:
```bash
git switch main 
# veya eski Git versiyonları için: git checkout main
```

**Tavsiye edilen eğitim akışı:**
Her adımı bitirdiğimizde `git add .`, `git commit -m "..."` ve `git tag step_X` yapacağız. Böylece eğitim repo'nu GitHub'a yüklediğinde, insanlar Tags sekmesinden ders ders tüm aşamaları görebilecekler.

---

## 📁 Bölüm 3: Resources (Kaynaklar) ve Keşif (Discovery)

Adım 6'da işlediğimiz kaynak listeleme ve okuma mantığını (Discovery) anlamak için şu benzetme çok işe yarar:

* **İstemci (Client)**: "Süper! Madem sende 'Resource' yeteneği var, şimdi bana menüyü getir. Elinde hangi kaynaklar var? (`resources/list` metodunu çağırır)."
* **Senin Kodun (Sunucu)**: "Buyur menüm: `config.json` var, `latest.log` var." (İşte **Discovery / Keşif** tam olarak budur!)

Sonra İstemci bu menüyü alır ve içerideki LLM'e (Yapay zekaya) sistem promptu olarak verir: *"Bak, elinin altında şu dosyalar var, istersen okuyabilirsin."* Model de ihtiyacı olduğunda bu dosyayı okumak için `resources/read` çağrısı yapar.

---

## 🛠️ Bölüm 4: Tools (Araçlar) Kayıt ve Listeleme

Adım 7'de, sunucumuzun dışarıya açtığı fonksiyonları (Tools) nasıl kaydettiğini ve istemciye sunduğunu işledik.

* **Geliştirici**: Sunucuya `calculate_price` adında bir fonksiyon yazar ve bunu `register_tool` ile sunucuya tanıtır. Tanıtırken fonksiyonun ne işe yaradığını (description) ve hangi parametreleri beklediğini (JSON Schema formatında `inputSchema`) belirtir.
* **İstemci (Client)**: `tools/list` isteği atarak sunucuda hangi araçların olduğunu sorar.
* **Sunucu**: Kayıtlı araçların listesini döner. Ama dikkat! Sunucu sadece fonksiyonun **şemasını** (tanımını) döner, fonksiyonun kendisini (kodunu) değil!

Bu sayede istemci (ve LLM), hangi araçları hangi parametrelerle çağırabileceğini öğrenmiş olur.

### 💡 Mimari Bakış ve Kritik Detaylar

Bir önceki adımda konuştuğumuz "Discovery (Keşif)" işlemi burada tam anlamıyla vücut buluyor.
Client `tools/list` isteği attığında, az önce kaydettiğimiz JSON şemasını alacak ve içerideki LLM'e şunu fısıldayacak:
*"Hey LLM, dış dünyada `get_product_price` diye bir fonksiyon var. Eğer bir fiyat öğrenmek istersen bana `product_name` ve `market` parametrelerini ver, ben o fonksiyonu senin için çalıştırtırım."*

İşte **Prompt Engineering**'in yerini **"Agentic Engineering"**in aldığı nokta burasıdır. Modeli eğitmeye veya devasa veriler yüklemeye gerek yoktur; ona sadece doğru şemalarla tanımlanmış araçlar vermek yeterlidir.

Araçlarımızı vitrine dizdik (List). Müşteri (LLM) vitrinden aracı seçip "Bunu çalıştır ve sonucu bana ver!" dediğinde ise **Adım 8: Tools Çalıştırma (Execution)** evresine geçmiş olacağız.

---

---

## ⚙️ Bölüm 5: Tools Çalıştırma (Execution) ve "Self-Healing"

Adım 8'de, modelin seçtiği aracı (Tool) çalıştırma ve sonucunu döndürme mantığını işledik. Burada çok kritik bir mimari kural vardır:

### 💡 Kritik Mimari Detaylar

Bu kısmı incelerken şu noktaya büyük bir yıldız koymalısınız:

> **"Neden fonksiyon çöktüğünde (Exception) JSON-RPC hatası fırlatmadık da, `isError: true` içeren başarılı bir mesaj döndük?"**

Bu, **Agent (Ajan) mimarisinin kalbidir!**

Eğer JSON-RPC hata kodu (örn: `-32603 Internal Error`) atarsan, aradaki "İstemci (Client)" program (örn: Claude Desktop) çöker veya işlemi tamamen keser. LLM ne olduğunu bilemez.

Ama MCP protokolü der ki: Eğer tool çalışırken bir hata olursa, bunu bir protokol hatası gibi değil, **"Aracın çıktısı bir hata mesajıdır"** şeklinde normale döndür ve `isError: true` bayrağını çek.

Böylece LLM şu metni okur: *"Çalıştırma hatası: Division by zero"*. Model bunu görünce der ki: *"Aaa, demek ki sıfıra bölme hatası yaptım, dur parametreyi değiştirip aracı tekrar çağırayım."* (Yani kendi kendini onarır / **Self-Healing**).

---

## 🛡️ Bölüm 6: Hata Yönetimi (Error Handling) ve Standartlaştırma

Aslında kodumuzu yazarken bir mimar gibi öngörülü davrandığımız için bu adımı kodun içine zaten yedirmiştik. Bu adımı incelerken şu kısa özeti gözden geçirmeniz yeterlidir:

* Geçersiz JSON formatında çökmemek için `PARSE_ERROR` (-32700) kullandık.
* El sıkışmadan gelenleri reddetmek için `INVALID_REQUEST` (-32600) kullandık.
* Olmayan bir aracı çağırdıklarında `METHOD_NOT_FOUND` (-32601) döndük.
* En önemlisi: Tool çalışırken kodumuz çökerse protokolü patlatmamak için `isError: true` bayrağını kullandık.

Böylece SDK'mız "Kurşun Geçirmez" (Bulletproof) hale geldi.

---

## 📦 Bölüm 7: Paketleme ve Yerel Yükleme (Publishing & Local Install)

Adım 10'da, yazdığımız kodun bir kütüphane (SDK) gibi kullanılabilmesi için paketleme mantığını işledik.

### ❓ `pip3 install` Neden Hata Veriyor?

Eğer terminalde `pip3 install primitive-mcp` yazarsanız şöyle bir hata alırsınız:
`ERROR: Could not find a version that satisfies the requirement primitive-mcp`

**Bu bir hata değildir!** Sadece yazdığımız kütüphaneyi henüz resmi PyPI (Python Package Index) sunucularına yüklemediğimiz için `pip` bunu internette bulamıyor.

### 🛠️ Çözüm: Yerel Geliştirme Modu (Editable Mode)

Kütüphanemizi internete yüklemeden, kendi bilgisayarımızda bir kütüphane gibi kullanabilmek için şu adımları izleriz:

1. Proje kök dizinine bir `pyproject.toml` dosyası ekleriz (Bu dosya Python'a buranın bir paket olduğunu söyler).
2. Terminalden şu komutu çalıştırarak projeyi "Geliştirme Modunda" sistemimize yükleriz:
   ```bash
   pip3 install -e .
   ```
   *(Sondaki nokta 'bu klasör' demektir, `-e` ise 'ben kodda değişiklik yaptıkça paketi güncelle' demektir).*

Böylece başka bir Python dosyasında `from src.PrimitiveMCP import PrimitiveMCP` diyerek kütüphanemizi kullanabiliriz.

---

## 🚀 Simülasyonu Çalıştırma

Şu ana kadar yazdığımız temel yapıyı ve simülasyonu test etmek için proje kök dizininde aşağıdaki komutu kullanabilirsiniz:

```bash
python3 src/simulation.py
```
