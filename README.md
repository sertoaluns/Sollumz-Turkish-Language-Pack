# Sollumz — Türkçe Dil Desteği Paketi (TR Hover)

Blender için Grand Theft Auto V modlama eklentisi olan resmi [**Sollumz**](https://github.com/Sollumz/Sollumz) (`v2.9.1`) eklentisine **Türkçe hover açıklamaları (tooltip)**, **Türkçe hata/uyarı/bilgi mesajları** ve **Türkçe harici log çevirisi** ekleyen topluluk çalışmasıdır.

> **Orijinal Proje ve Atıf:**
> Bu depo, [**Sollumz/Sollumz**](https://github.com/Sollumz/Sollumz) projesinin **Skylumz**, **Colton Fox**, **alexguirre** ve açık kaynak katkıcıları tarafından geliştirilen `v2.9.1` sürümü üzerine kuruludur. Eklentinin tüm çekirdek işlevleri orijinal Sollumz projesine aittir.
>
> - **Orijinal Repo:** [https://github.com/Sollumz/Sollumz](https://github.com/Sollumz/Sollumz)
> - **Resmi Dokümantasyon (Wiki):** [https://docs.sollumz.org/](https://docs.sollumz.org/)
> - **Resmi Discord Sunucusu:** [https://discord.sollumz.org/](https://discord.sollumz.org/)
>
> **Yönlendirme:** Eklentinin çekirdek çalışma mantığıyla ilgili teknik hatalar, yeni özellik istekleri veya GTA V / Blender kullanım desteği için lütfen orijinal [**Sollumz/Sollumz**](https://github.com/Sollumz/Sollumz) reposuna ve resmi Discord/Wiki kanallarına başvurun. Yalnızca **Türkçe çeviri, açıklama veya paketleme** ile ilgili bildirimler için bu deponun [Issues](https://github.com/sertoaluns/Sollumz-Turkish-Language-Pack/issues) bölümünü kullanabilirsiniz.

---

## Neden "TR Hover" Yaklaşımı?

GTA V / FiveM modlama dünyasındaki eğitim videoları, dokümanlar ve CodeWalker terimleri İngilizce menü/düğme adlarını kullanır. Bu yüzden:
- Düğme ve parametre başlıkları (`name`) **orijinal İngilizce** haliyle korundu (rehberlerle birebir uyum için).
- Fareyle üzerine gelindiğinde açılan **tüm hover açıklamaları (`description` / tooltips)**, **açılır liste seçenek açıklamaları**, **hata/uyarı/bilgi mesajları** ve **harici log çıktıları** tamamen Türkçeleştirildi.

---

## Ne Yaptık? Neler Değişti?

Resmi `Sollumz v2.9.1` kaynak kodu temel alınarak toplam **124 kaynak dosyada** (`+1194 / -1329` satır) değişiklik yapıldı:

1. **Eklenti Kimliği ve İzin Metinleri (`__init__.py`, `blender_manifest.toml`)**
   - Eklenti adı `Sollumz (TR Hover)`, açıklama metni Türkçe olacak şekilde güncellendi.
   - Blender sürüm uyumluluğu ve aynı anda birden fazla Sollumz sürümünün aktif olmasını engelleyen uyarı mesajları Türkçeleştirildi.
   - Blender 4.2+ manifest izin açıklamaları (`files`, `clipboard`, `network`) Türkçeleştirildi.

2. **Harici Log Çeviri Katmanı (`logger.py`)**
   - `_translate_external_log` fonksiyonu eklendi. `szio` ve benzeri harici kütüphanelerden gelen yaygın İngilizce hata/uyarı kalıpları (`Failed to`, `Could not`, `Unsupported`, `Unknown`, `Invalid`, `Missing`, `not found`, `does not exist`, `not supported`, `No `) konsol ve Blender log çıktılarında otomatik olarak Türkçeleştirilir.

3. **Eklenti Tercihleri, Ana Arayüz ve Genel Operatörler (Kök Modüller — 12 dosya)**
   - `sollumz_preferences.py`, `sollumz_operators.py`, `sollumz_properties.py`, `sollumz_ui.py`, `sollumz_helper.py`, `dependencies.py`, `iecontext.py`, `lods.py`, `tabbed_panels.py` dosyalarındaki tüm içe/dışa aktarım ayar açıklamaları, Native/CW XML/Gen8-Gen9 seçenek ipuçları, bağımlılık kurulum mesajları, LOD araçları ve panel uyarıları Türkçeleştirildi.

4. **YDR — Drawable, Kumaş, Kablo, Işık ve Materyal (24 dosya)**
   - Drawable özellikleri, LOD araçları, materyal/shader operatörleri, ışık yanıp sönme (`light_flashiness.py`) ve `render_bucket.py` açıklamaları, kablo ve kumaş (karakter/çevre kumaşı) hata/uyarıları Türkçeleştirildi.
   - Orijinal kodda açıklaması bulunmayan birçok teknik parametreye (örneğin `CharClothProperties` içindeki `weight`, `num_pin_radius_sets`, `pin_radius_scale`, `pin_radius_threshold`, `wind_scale` gibi kumaş fiziği ayarlarına) sıfırdan öğretici Türkçe hover açıklamaları eklendi.

5. **YMAP & YMAP Next — Harita, Çim, Cargen ve LOD Hiyerarşisi (22 dosya)**
   - Harita operatörleri, harita özellikleri, filtre seçenekleri, çim (grass) geometri düğümleri, araç oluşturucu (cargen), instancing, LOD ışıkları, LOD hiyerarşisi katman araçları ve ön ayarların hover açıklamaları ile hata/uyarı mesajları Türkçeleştirildi.

6. **YTYP — Archetype, MLO ve Uzantılar (18 dosya)**
   - Archetype, MLO oda/portal/entity/timecycle ön ayarları, uzantı (extension) özellikleri ve içe/dışa aktarım mesajları Türkçeleştirildi.

7. **Paylaşılan Altyapı — Oyun Varlıkları, Ön Ayarlar ve Shader İfadeleri (`shared/` — 13 dosya)**
   - Oyun dosyaları, varlık kataloğu/kütüphanesi operatörleri, ön ayar (preset) geçiş ve yönetim mesajları, çoklu seçim, geometri ve shader ifade derleyici hataları Türkçeleştirildi.

8. **YBN — Çarpışma (Collision) (8 dosya)**
   - Çarpışma materyalleri, bayrak ön ayarları, YBN özellikleri, operatörler, arayüz mesajı ve içe/dışa aktarım hata/uyarıları Türkçeleştirildi.

9. **Editor Tools — Vertex Paint Araçları (7 dosya)**
   - Gradient, Isolate, MultiProxy, Palette, Terrain, Transfer ve yardımcı araçların hover açıklamaları ile hata mesajları Türkçeleştirildi.

10. **YFT — Fragment ve Araç/Prop Fiziği (6 dosya)**
    - Fragment özellikleri, kemik/parça fizik ön ayarları, birleştirici (merger), operatörler ve YFT içe/dışa aktarım mesajları Türkçeleştirildi.

11. **YCD — Animasyon (4 dosya) & YTD — Doku Sözlüğü (4 dosya)**
    - Animasyon (YCD) operatör/özellik/UI/export ve doku sözlüğü (TXD/YTD) operatör/özellik/UI/export açıklamaları ile hata mesajları Türkçeleştirildi.

12. **Yardımcı Araçlar, CLI ve YDD (`tools/`, `cli/`, `ydd/` — 6 dosya)**
    - Animasyon yardımcısı, eksik doku bulucu, mesh yardımcısı, CLI komut açıklamaları ve YDD içe aktarım hataları Türkçeleştirildi.

13. **GitHub Paketleme ve Sürüm Otomasyonu**
    - Resmi Sollumz reposuna ait deploy tetikleyicisi `ci.yml` içinden temizlendi.
    - Yeni etiket (`v*-tr*`) atıldığında Blender'a doğrudan kurulabilecek `.zip` paketini otomatik üreten [release.yml](./.github/workflows/release.yml) iş akışı eklendi.

> **124 dosyanın tamamının tek tek dökümü** için [CHANGELOG_TR.md](./CHANGELOG_TR.md) dosyasına bakın.

---

## Kurulum

1. [Releases](https://github.com/sertoaluns/Sollumz-Turkish-Language-Pack/releases) sayfasından en güncel `Sollumz-v2.9.1-tr.*.zip` dosyasını indirin.
2. Blender'da daha önce kurulu başka bir **Sollumz** sürümü varsa **Edit > Preferences > Add-ons / Get Extensions** bölümünden devre dışı bırakın veya kaldırın *(aynı anda yalnızca bir Sollumz sürümü etkin olabilir)*.
3. **Blender 4.2+:** `Edit > Preferences > Get Extensions` ekranında sağ üstteki ok menüsünden **Install from Disk...** seçeneğini seçin ve indirdiğiniz `.zip` dosyasını yükleyin.
4. Eklenti listesinde **Sollumz (TR Hover)** eklentisinin aktif olduğunu doğrulayın.

---

## Gereksinimler ve Uyumluluk

- **Test Edilen Sürüm:** Blender **5.2 LTS** (kararlı sürüm) üzerinde test edildi.
- **Uyumlu Sürümler:** **Blender 4.2 ve üzeri** sürümlerle uyumludur (`blender_manifest.toml` minimum sürüm: `4.2.0`).
- **Desteklenmeyen Sürümler:** **Blender 3.6 ve daha eski** sürümler ile çalışmaz.
- **Önerilen:** Güncel [CodeWalker](https://discord.gg/codewalker) sürümü

---

## Lisans

Bu çalışma, orijinal [**Sollumz**](https://github.com/Sollumz/Sollumz) projesinin lisansı olan **GNU General Public License v3.0 (GPL-3.0-or-later)** kapsamında dağıtılmaktadır.

Orijinal Telif Hakkı: `Copyright (C) 2020-2025 Skylumz, Colton and alexguirre`
Detaylar için [LICENSE](./LICENSE) dosyasına bakın.
