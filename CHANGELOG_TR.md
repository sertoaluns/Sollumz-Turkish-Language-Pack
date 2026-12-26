# Yapılan Değişiklikler — Türkçe Dil Desteği (Tek Tek Dosya Dökümü)

Bu belge, resmi [**Sollumz/Sollumz**](https://github.com/Sollumz/Sollumz) (`v2.9.1`, commit `7ecccac`) sürümü üzerine [**sertoaluns/Sollumz-Turkish-Language-Pack**](https://github.com/sertoaluns/Sollumz-Turkish-Language-Pack) kapsamında yapılan tüm değişiklikleri **dosya dosya** listeler.

---

## Sürüm: `v2.9.1-tr.1`

- **Taban Orijinal Sürüm:** [Sollumz v2.9.1](https://github.com/Sollumz/Sollumz/releases/tag/v2.9.1)
- **Blender Uyumluluğu:** Blender **5.2 LTS** (kararlı sürüm) ile test edildi. **Blender 4.2 ve üzeri** sürümlerle uyumludur; **Blender 3.6 ve daha eski** sürümlerle çalışmaz.
- **Toplam Değiştirilen Kaynak Dosya:** 124 dosya (`+1194 / -1329` satır)
- **Çeviri Stratejisi:** `TR Hover` — İngilizce teknik terimler ve düğme isimleri korunarak tüm hover açıklamaları (`description`), seçenek açıklamaları, hata/uyarı/bilgi mesajları ve harici log çıktıları Türkçeleştirildi.

---

### 1. Kök ve Çekirdek Dosyalar (12 dosya)

| Dosya | Yapılan Değişiklik Türü | Açıklama |
| :--- | :--- | :--- |
| `__init__.py` | Arayüz/mesaj | Eklenti adı `Sollumz (TR Hover)`, açıklama, Blender sürüm ve çakışan sürüm hata mesajları Türkçeleştirildi |
| `blender_manifest.toml` | Metin/açıklama | Eklenti adı, alt başlık (tagline) ve `files`, `clipboard`, `network` izin açıklamaları Türkçeleştirildi |
| `dependencies.py` | Hover/açıklama, hata/uyarı/log | Bağımlılık (`szio` / PyMateria) kurulum açıklamaları ve hata/durum mesajları Türkçeleştirildi |
| `iecontext.py` | Hata/uyarı/log | İçe/dışa aktarım bağlamı hata ve uyarı mesajları Türkçeleştirildi |
| `lods.py` | Hover/açıklama, hata/uyarı/log | LOD seviyesi açıklamaları ve yönetim uyarıları Türkçeleştirildi |
| `logger.py` | Yeni özellik / çeviri katmanı | Harici kütüphane loglarını (`Failed to`, `Could not`, `Invalid`, `Missing` vb.) Türkçeleştiren `_translate_external_log` eklendi |
| `sollumz_helper.py` | Hata/uyarı/log | Yardımcı işlem hata ve uyarı mesajları Türkçeleştirildi |
| `sollumz_operators.py` | Hover/açıklama, hata/uyarı/log | Genel Sollumz operatörlerinin hover açıklamaları ve rapor mesajları Türkçeleştirildi |
| `sollumz_preferences.py` | Hover/açıklama, seçenek açıklaması, hata/uyarı/log | İçe/dışa aktarım tercihleri, Native/CW XML ve Gen8/Gen9 açıklamaları, eklenti ayar ipuçları Türkçeleştirildi |
| `sollumz_properties.py` | Hover/açıklama, hata/uyarı/log | Temel Sollumz özellik açıklamaları ve doğrulama mesajları Türkçeleştirildi |
| `sollumz_ui.py` | Hata/uyarı/log | Liste yardımcıları ve bayrak paneli istisna/hata mesajları Türkçeleştirildi |
| `tabbed_panels.py` | Hover/açıklama, hata/uyarı/log | Sekmeli panel açıklamaları ve hata mesajları Türkçeleştirildi |

---

### 2. YDR — Drawable, Kumaş, Kablo, Işık ve Materyal (24 dosya)

| Dosya | Yapılan Değişiklik Türü |
| :--- | :--- |
| `ydr/cable.py` | Kablo metin/açıklama çevirisi |
| `ydr/cable_mesh_builder.py` | Kablo mesh oluşturucu hata/uyarı/log çevirisi |
| `ydr/cloth.py` | Kumaş (cloth) genel metin/açıklama çevirisi |
| `ydr/cloth_char.py` | Karakter kumaşı hata/uyarı/log çevirisi |
| `ydr/cloth_diagnostics.py` | Kumaş tanılama hata/uyarı/log çevirisi |
| `ydr/cloth_env.py` | Çevre kumaşı metin/açıklama çevirisi |
| `ydr/gizmos/light_manipulators/culling_plane.py` | Işık culling plane gizmo hover/açıklama çevirisi |
| `ydr/gta5/presets/light.py` | Işık ön ayarı hover/açıklama çevirisi |
| `ydr/gta5/presets/shader.py` | Shader ön ayarı hover/açıklama çevirisi |
| `ydr/light_flashiness.py` | Işık yanıp sönme (flashiness) seçenek açıklamaları çevirisi |
| `ydr/lights.py` | Işık metin/açıklama çevirisi |
| `ydr/mesh_builder.py` | Mesh oluşturucu hata/uyarı/log çevirisi |
| `ydr/operators/cables.py` | Kablo operatörleri hover/açıklama çevirisi |
| `ydr/operators/cloths.py` | Kumaş operatörleri hover/açıklama ve hata/uyarı/log çevirisi |
| `ydr/operators/drawables.py` | Drawable operatörleri hover/açıklama ve hata/uyarı/log çevirisi |
| `ydr/operators/lod_tools.py` | LOD araçları hover/açıklama, seçenek açıklaması ve hata/uyarı/log çevirisi |
| `ydr/operators/materials.py` | Materyal operatörleri hata/uyarı/log çevirisi |
| `ydr/properties.py` | Drawable & karakter kumaş fiziği (`CharClothProperties`) için yeni/güncel hover ve seçenek açıklamaları |
| `ydr/render_bucket.py` | Render bucket seçenek açıklamaları çevirisi |
| `ydr/shader_materials.py` | Shader materyal hover/açıklama ve hata/uyarı/log çevirisi |
| `ydr/ui.py` | YDR paneli hover/açıklama ve arayüz/mesaj çevirisi |
| `ydr/vertex_buffer_builder.py` | Vertex buffer oluşturucu metin/açıklama çevirisi |
| `ydr/ydrexport.py` | YDR dışa aktarım hata/uyarı/log çevirisi |
| `ydr/ydrimport.py` | YDR içe aktarım metin/açıklama çevirisi |

---

### 3. YMAP ve YMAP Next — Harita, Çim, Cargen ve LOD Hiyerarşisi (22 dosya)

| Dosya | Yapılan Değişiklik Türü |
| :--- | :--- |
| `ymap/operators.py` | Klasik YMAP operatörleri hover/açıklama çevirisi |
| `ymap/ymapexport.py` | Klasik YMAP dışa aktarım metin/açıklama çevirisi |
| `ymap_next/grass/geonodes.py` | Çim geometri düğümleri hata/uyarı/log çevirisi |
| `ymap_next/gta5/presets/cargen.py` | Cargen ön ayarı hover/açıklama çevirisi |
| `ymap_next/gta5/presets/entity.py` | Entity ön ayarı hover/açıklama çevirisi |
| `ymap_next/gta5/presets/grass_batch.py` | Çim grubu ön ayarı hover/açıklama çevirisi |
| `ymap_next/gta5/presets/grass_template.py` | Çim şablonu ön ayarı hover/açıklama çevirisi |
| `ymap_next/gta5/presets/timecycle_modifier.py` | Timecycle değiştirici ön ayarı hover/açıklama çevirisi |
| `ymap_next/instancing.py` | Instancing metin/açıklama çevirisi |
| `ymap_next/operators/cargens.py` | Cargen operatörleri hover/açıklama ve hata/uyarı/log çevirisi |
| `ymap_next/operators/grass.py` | Çim operatörleri hover/açıklama çevirisi |
| `ymap_next/operators/import_export.py` | YMAP içe/dışa aktarım operatörleri hover/açıklama ve hata/uyarı/log çevirisi |
| `ymap_next/operators/instancing.py` | Instancing operatörleri hover/açıklama ve hata/uyarı/log çevirisi |
| `ymap_next/operators/lod_lights.py` | LOD ışıkları operatörleri hata/uyarı/log çevirisi |
| `ymap_next/operators/map.py` | Harita operatörleri hover/açıklama, seçenek açıklaması ve hata/uyarı/log çevirisi |
| `ymap_next/overlays/lod_hierarchy.py` | LOD hiyerarşisi katmanı hover/açıklama çevirisi |
| `ymap_next/overlays/lod_hierarchy_interact.py` | LOD hiyerarşisi etkileşim hover/açıklama çevirisi |
| `ymap_next/overlays/lod_hierarchy_tool.py` | LOD hiyerarşisi aracı hover/açıklama çevirisi |
| `ymap_next/properties/filters.py` | Harita filtreleri seçenek açıklamaları çevirisi |
| `ymap_next/properties/map.py` | Harita özellikleri hover/açıklama ve hata/uyarı/log çevirisi |
| `ymap_next/ymapexport.py` | YMAP Next dışa aktarım hata/uyarı/log çevirisi |
| `ymap_next/ymapimport.py` | YMAP Next içe aktarım metin/açıklama çevirisi |

---

### 4. YTYP — Archetype, MLO ve Uzantılar (18 dosya)

| Dosya | Yapılan Değişiklik Türü |
| :--- | :--- |
| `ytyp/gta5/presets/archetype.py` | Archetype ön ayarı hover/açıklama çevirisi |
| `ytyp/gta5/presets/extension.py` | Uzantı ön ayarı metin/açıklama çevirisi |
| `ytyp/gta5/presets/mlo_entity.py` | MLO entity ön ayarı hover/açıklama çevirisi |
| `ytyp/gta5/presets/mlo_portal.py` | MLO portal ön ayarı hover/açıklama çevirisi |
| `ytyp/gta5/presets/mlo_room.py` | MLO oda ön ayarı hover/açıklama çevirisi |
| `ytyp/gta5/presets/mlo_timecycle_modifier.py` | MLO timecycle ön ayarı hover/açıklama çevirisi |
| `ytyp/operators/entity.py` | Entity operatörleri hover/açıklama çevirisi |
| `ytyp/operators/extensions.py` | Uzantı operatörleri hata/uyarı/log çevirisi |
| `ytyp/operators/mlo.py` | MLO operatörleri hover/açıklama ve hata/uyarı/log çevirisi |
| `ytyp/operators/portal.py` | Portal operatörleri hata/uyarı/log çevirisi |
| `ytyp/operators/room.py` | Oda operatörleri metin/açıklama çevirisi |
| `ytyp/operators/ytyp.py` | YTYP operatörleri metin/açıklama çevirisi |
| `ytyp/properties/extensions.py` | Uzantı özellikleri hover/açıklama çevirisi |
| `ytyp/properties/mlo.py` | MLO özellikleri hover/açıklama ve seçenek açıklaması çevirisi |
| `ytyp/properties/ytyp.py` | YTYP özellikleri hover/açıklama çevirisi |
| `ytyp/tools/__init__.py` | YTYP araçları hover/açıklama çevirisi |
| `ytyp/ytypexport.py` | YTYP dışa aktarım metin/açıklama çevirisi |
| `ytyp/ytypimport.py` | YTYP içe aktarım hata/uyarı/log çevirisi |

---

### 5. Shared — Paylaşılan Altyapı (13 dosya)

| Dosya | Yapılan Değişiklik Türü |
| :--- | :--- |
| `shared/game_assets/catalog.py` | Varlık kataloğu hata/uyarı/log çevirisi |
| `shared/game_assets/game_files.py` | Oyun dosyaları hata/uyarı/log çevirisi |
| `shared/game_assets/library.py` | Varlık kütüphanesi hata/uyarı/log çevirisi |
| `shared/game_assets/operators.py` | Oyun varlığı operatörleri hover/açıklama ve hata/uyarı/log çevirisi |
| `shared/geometry.py` | Geometri hata/uyarı/log çevirisi |
| `shared/multiselection.py` | Çoklu seçim hover/açıklama ve hata/uyarı/log çevirisi |
| `shared/presets/core.py` | Ön ayar çekirdeği hata/uyarı/log çevirisi |
| `shared/presets/migration.py` | Ön ayar sürüm geçişi hata/uyarı/log çevirisi |
| `shared/presets/operators.py` | Ön ayar operatörleri hover/açıklama ve hata/uyarı/log çevirisi |
| `shared/presets/store.py` | Ön ayar deposu hata/uyarı/log çevirisi |
| `shared/process_pool.py` | İşlem havuzu hata/uyarı/log çevirisi |
| `shared/shader_expr/compiler.py` | Shader ifade derleyici hata/uyarı/log çevirisi |
| `shared/shader_expr/expr.py` | Shader ifadeleri hata/uyarı/log çevirisi |

---

### 6. YBN — Çarpışma / Collision (8 dosya)

| Dosya | Yapılan Değişiklik Türü |
| :--- | :--- |
| `ybn/collision_materials.py` | Çarpışma materyali hata/uyarı/log çevirisi |
| `ybn/gta5/presets/collision_material.py` | Çarpışma materyali ön ayarı hover/açıklama çevirisi |
| `ybn/gta5/presets/flag.py` | Çarpışma bayrağı ön ayarı hover/açıklama çevirisi |
| `ybn/operators.py` | YBN operatörleri hover/açıklama ve hata/uyarı/log çevirisi |
| `ybn/properties.py` | YBN özellikleri hover/açıklama ve seçenek açıklaması çevirisi |
| `ybn/ui.py` | YBN arayüz metin/mesaj çevirisi |
| `ybn/ybnexport.py` | YBN dışa aktarım hata/uyarı/log çevirisi |
| `ybn/ybnimport.py` | YBN içe aktarım hata/uyarı/log çevirisi |

---

### 7. Editor Tools — Vertex Paint Araçları (7 dosya)

| Dosya | Yapılan Değişiklik Türü |
| :--- | :--- |
| `editor_tools/vertex_paint/gradient.py` | Gradient aracı hover/açıklama ve hata/uyarı/log çevirisi |
| `editor_tools/vertex_paint/isolate.py` | İzole etme aracı hover/açıklama çevirisi |
| `editor_tools/vertex_paint/multiproxy.py` | MultiProxy aracı hover/açıklama çevirisi |
| `editor_tools/vertex_paint/palette.py` | Palet aracı hover/açıklama ve hata/uyarı/log çevirisi |
| `editor_tools/vertex_paint/terrain.py` | Arazi (terrain) aracı hata/uyarı/log çevirisi |
| `editor_tools/vertex_paint/transfer.py` | Aktarım (transfer) aracı hover/açıklama ve hata/uyarı/log çevirisi |
| `editor_tools/vertex_paint/utils.py` | Vertex Paint yardımcıları hata/uyarı/log çevirisi |

---

### 8. YFT — Fragment (6 dosya)

| Dosya | Yapılan Değişiklik Türü |
| :--- | :--- |
| `yft/fragment_merger.py` | Fragment birleştirici metin/açıklama çevirisi |
| `yft/gta5/presets/bone_fragment_physics.py` | Kemik/parça fizik ön ayarı hover/açıklama çevirisi |
| `yft/operators.py` | YFT operatörleri hover/açıklama ve hata/uyarı/log çevirisi |
| `yft/properties.py` | YFT özellikleri hover/açıklama ve seçenek açıklaması çevirisi |
| `yft/yftexport.py` | YFT dışa aktarım hata/uyarı/log çevirisi |
| `yft/yftimport.py` | YFT içe aktarım hata/uyarı/log çevirisi |

---

### 9. YCD — Animasyon (4 dosya) & YTD — Doku Sözlüğü (4 dosya)

| Dosya | Yapılan Değişiklik Türü |
| :--- | :--- |
| `ycd/operators.py` | Animasyon operatörleri hover/açıklama, seçenek açıklaması ve hata/uyarı/log çevirisi |
| `ycd/properties.py` | Animasyon özellikleri hover/açıklama çevirisi |
| `ycd/ui.py` | Animasyon arayüzü hover/açıklama çevirisi |
| `ycd/ycdexport.py` | YCD dışa aktarım hata/uyarı/log çevirisi |
| `ytd/operators/txd.py` | TXD operatörleri hata/uyarı/log çevirisi |
| `ytd/properties.py` | YTD özellikleri metin/açıklama çevirisi |
| `ytd/ui.py` | YTD arayüzü hata/uyarı/log çevirisi |
| `ytd/ytdexport.py` | YTD dışa aktarım hata/uyarı/log çevirisi |

---

### 10. Yardımcı Araçlar, CLI ve YDD (6 dosya)

| Dosya | Yapılan Değişiklik Türü |
| :--- | :--- |
| `tools/animationhelper.py` | Animasyon yardımcısı hata/uyarı/log çevirisi |
| `tools/find_missing_textures.py` | Eksik doku bulucu hata/uyarı/log çevirisi |
| `tools/meshhelper.py` | Mesh yardımcısı hata/uyarı/log çevirisi |
| `cli/command_create_asset_library.py` | Varlık kütüphanesi CLI hover/açıklama çevirisi |
| `cli/command_perf_ie.py` | Performans testi CLI hover/açıklama çevirisi |
| `ydd/yddimport.py` | YDD içe aktarım hata/uyarı/log çevirisi |

---

### 11. GitHub ve Depo Yapılandırması (4 dosya)

| Dosya | Yapılan Değişiklik |
| :--- | :--- |
| `README.md` | Türkçe proje tanıtımı, yapılanların özeti, kurulum rehberi ve orijinal [Sollumz/Sollumz](https://github.com/Sollumz/Sollumz) atıf/yönlendirmesi eklendi |
| `CHANGELOG_TR.md` | 124 dosyanın tek tek Türkçe değişiklik dökümü oluşturuldu |
| `.github/workflows/ci.yml` & `issue_labeler.yml` | Orijinal Sollumz reposuna ait CI ve issue etiketleme iş akışları kaldırıldı |
| `.github/workflows/release.yml` | `v*-tr*` etiketi pushlandığında otomatik Blender `.zip` paketi ve GitHub Release oluşturan iş akışı eklendi |
| `.gitignore` | Paketlenen `Sollumz-*.zip` arşivleri dışlandı |
