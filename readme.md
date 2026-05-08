# MCP (Model Context Protocol) Sıfırdan SDK Yapımı - Eğitim Rehberi

Bu proje, Model Context Protocol (MCP) mantığını en temel seviyede kavramak ve kendi "primitive" SDK'nızı yazmak için hazırlanmış adım adım bir eğitim serisidir.

---

## 🎓 Öğrenci Perspektifi: Bu Eğitimi Nasıl Takip Etmelisiniz?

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
Diyelim ki 5. adıma geldin ama öğrencilerine 1. adımın kodunu göstermek istiyorsun. Şu komutu yazman yeterli:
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

## 🚀 Simülasyonu Çalıştırma

Şu ana kadar yazdığımız temel yapıyı ve simülasyonu test etmek için proje kök dizininde aşağıdaki komutu kullanabilirsiniz:

```bash
python3 src/simulation.py
```
