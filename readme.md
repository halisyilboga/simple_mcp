Request (İstek): İstemci bir şey ister, sunucu bir yanıt (Response) dönmek zorundadır. (Örn: id alanı olan bir JSON).

Response (Yanıt): Bir Request'e verilen cevap veya hata mesajı.

Notification (Bildirim): Cevap beklenmeyen, "sadece bilgin olsun" tarzı tek yönlü mesajlar. (Örn: id alanı olmayan bir JSON).


``` json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": { ... }
}
```


Altın Kural: Sunucumuz sadece sys.stdin üzerinden okuma yapacak ve sys.stdout üzerinden modele JSON dönecektir. Eğer print() kullanarak ekrana log basarsak, modelin JSON okuyucusu bozulur ve sistem çöker! Bu yüzden tüm loglar sys.stderr üzerinden akmalıdır.

---

## 🚀 Simülasyonu Çalıştırma

Simülasyonu çalıştırmak için proje kök dizininde aşağıdaki komutu kullanabilirsiniz:

```bash
python3 src/simulation.py
```

Bu komut, ayrılmış olan simülasyon modülünü çalıştırır ve sunucunun JSON-RPC mesajlarına nasıl yanıt verdiğini gösterir.
