# ArchiveOS sayacı

- `indirme.txt`: sitedeki İndir düğmesine basılınca istenir.
- `aktif.txt`: ArchiveOS kurulu bilgisayar günde en çok bir kez ister. Ad, dosya veya kimlik gönderilmez. Sanal makineler istemez. Store > Ayarlar'dan kapatılabilir.

GitHub iki dosyanın indirme sayısını tutar. `say.py` günde bir kez farkı hesaplar ve `sayi.json` dosyasına yazar. Son 7 günün ortalamasının 3 katını (en az 20) ve son günün 1,5 katını geçen artış bekletilir. Artış 3 gün üst üste sürerse gerçek sayılır ve bekleyen günler de eklenir. Bu sayılar yaklaşıktır, gerçek indirme ve kullanımı göstermeyebilir.

## Son 30 gün

<!-- tablo -->
| Gün | Aktif | İndirme |
|---|---|---|
| 2027-01-01 | 1 | 2 |
| 2026-12-31 | 3 | 4 |
| 2026-12-30 | – | – |
