# Config Drift

İki JSON yapılandırmasının arasındaki farkı alan bazında raporlayan bir komut satırı aracı. Sürüm numarası gibi sık değişen alanlar hariç tutulabilir. Çıkış kodu sayesinde araç bir CI adımında da kullanılabilir.

*English summary: A JSON configuration diff CLI with JSON Pointer paths, configurable ignores, and CI-friendly exit codes.*

## Kurulum ve örnek çalıştırma

Python 3.11 veya üzeri yeterli.

```sh
git clone https://github.com/goksuduzgun-stack/config-drift.git
cd config-drift
python3 config_drift.py baseline.json current.json --ignore /build --format json
```

Örnek çağrı `/features/reports` ve `/service/replicas` alanlarının değiştiğini, `/service/region` alanının eklendiğini bildirir. `/build` altındaki değişiklikler karşılaştırma dışında kalır.

## Seçenekler ve çıktı

| Seçenek | İşlevi |
| --- | --- |
| `--ignore /build` | Belirtilen JSON Pointer yolunu ve alt ağacını hariç tutar. Birden çok kez kullanılabilir. |
| `--format text` | Terminalde okunabilir satırlar üretir. |
| `--format json` | Her fark için `path` ve `change` alanları içeren JSON dizisi üretir. |

| Çıkış kodu | Anlamı |
| --- | --- |
| `0` | Fark bulunmadı. |
| `1` | Fark bulundu. |
| `2` | Girdi okunamadı veya karşılaştırma yapılamadı. |

## Karşılaştırma kuralları

JSON nesneleri anahtara göre, diziler konuma göre karşılaştırılır. Dizi sırası değiştiğinde birden fazla fark kaydı oluşabilir. JSON Pointer içinde eğik çizgi `~1`, tilde `~0` ile gösterilir. Çıktı alan değerlerini içermez. Aynı nesnede tekrarlanan JSON anahtarları geçersiz girdi sayılır.

```sh
python3 -m unittest -v
```

İki test, iç içe alanları hariç tutma, JSON Pointer kaçışları, tür farkları, çıkış kodları ve değerlerin çıktıya yazılmaması davranışını doğrular.
