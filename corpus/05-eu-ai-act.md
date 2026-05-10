# AB Yapay Zeka Tüzüğü (EU AI Act) — Türkçe Özet

> **Not:** Bu doküman, AB Tüzük No. 2024/1689'un (EU AI Act) Türkçe özetidir. Resmi metin için EUR-Lex'e bakınız.

## Bağlam ve Yürürlük

EU AI Act, 13 Mart 2024'te Avrupa Parlamentosu tarafından kabul edilmiş, 1 Ağustos 2024'te yürürlüğe girmiştir. Aşamalı geçiş süreleri ile uygulanmaktadır:

- **2 Şubat 2025**: Yasaklanan AI uygulamaları yürürlüğe girdi
- **2 Ağustos 2025**: Genel amaçlı AI (GPAI) yükümlülükleri yürürlüğe girdi
- **2 Ağustos 2026**: Yüksek riskli sistemlerin büyük kısmı uyumlu olmalı (mevcut tarihimiz itibariyle yakındır)
- **2 Ağustos 2027**: Tam uyum (kalan yüksek riskli sistemler dahil)

## Kapsam

Tüzük, AB pazarına AI sistemi sunan veya AB'de bulunan kişilere AI sistemiyle hizmet veren herkesi kapsar. Bu, **AB dışında yerleşik olsa bile** geçerlidir — Türk şirketleri için kritik bir nokta. Eğer Türk bir şirket AB'deki müşterilere AI çıktısı üretiyorsa, Tüzük'e uymak zorundadır.

### Kapsam Dışı

- Askeri amaçlı AI sistemleri
- Üçüncü ülkelerin (AB dışı) kamu otoritelerinin yargı veya kolluk amaçlı kullandığı AI (Tüzük'ün koşulları çerçevesinde)
- Sırf bilimsel araştırma amaçlı AI
- Açık kaynak modeller (sınırlı istisnalarla; sistemik riskli GPAI'lar için bu istisna uygulanmaz)

## Risk Bazlı Yaklaşım

### 1) Yasaklanan Uygulamalar (Madde 5)

Şubat 2025'ten itibaren tamamen yasaklanmıştır:

- Bilinçaltı, manipülatif veya aldatıcı tekniklerle önemli zarara yol açan AI
- Bireylerin yaş, engellilik veya sosyal/ekonomik zayıflıklarını sömürerek zarara yol açan AI
- Sosyal puanlama (kamu otoritelerince)
- Geleneksel polislik araçlarına ek olarak yalnızca profilleme veya kişilik özelliklerine dayanan suç riski tahmini
- İnternet veya CCTV görüntülerinden yüz tanıma veritabanlarının hedeflenmemiş şekilde oluşturulması
- İşyeri ve eğitim ortamlarında duygu tanıma (tıbbi/güvenlik istisnaları hariç)
- Hassas özelliklere göre biyometrik kategorileme (ırk, siyasi görüş vs.)
- Gerçek zamanlı uzaktan biyometrik kimlik tespiti (kolluk için, çok sınırlı istisnalar)

### 2) Yüksek Riskli Sistemler (Madde 6 ve EK III)

Üç ana grupta tanımlanır:

**Grup A — Ürün güvenliği:** Tüzük'ün EK I'inde sayılan ürün düzenlemeleri (medikal cihazlar, otomotiv, oyuncak vs.) kapsamında AI bileşeni içeren ürünler.

**Grup B — Belirli alanlardaki AI sistemleri (EK III):**

- Biyometrik (yasaklanmamış kullanımlar)
- Kritik altyapı yönetimi
- Eğitim ve mesleki eğitim (kabul, değerlendirme, atama)
- İstihdam, çalışan yönetimi
- Temel kamu/özel hizmetlere erişim (sosyal yardım, sağlık, kredi puanlama, sigorta primlerinin belirlenmesi, acil durum müdahale önceliklendirme)
- Kolluk faaliyetleri (delil değerlendirme, polygraph yerine geçen sistemler vs.)
- Göç, sığınma ve sınır kontrolü
- Adalete erişim ve demokratik süreçler

### 3) Yüksek Riskli Sistemlerin Yükümlülükleri (Madde 8-15)

Sağlayıcılar (provider) için temel yükümlülükler:

**a) Risk yönetim sistemi (Madde 9):** Sistemin yaşam döngüsü boyunca uygulanır. Bilinen ve öngörülebilir riskler tanımlanır, makul tedbirler alınır, kalan riskler dokümante edilir.

**b) Veri ve veri yönetişimi (Madde 10):**
- Eğitim, doğrulama ve test verileri uygun kalitede olmalı
- Bias kontrolü yapılmalı
- İlgili coğrafya/grupta temsil edilebilirlik
- Veri toplama süreçleri belgelenmeli

**c) Teknik dokümantasyon (Madde 11):** EK IV'te detaylandırılmıştır. Sistemin amacı, mimarisi, eğitim verisi, performans metrikleri, kullanım sınırları, insan denetim mekanizmaları.

**d) Loglama yetenekleri (Madde 12):** Sistem otomatik olarak olayları loglar. Logların izlenebilir ve denetlenebilir olması.

**e) Şeffaflık ve kullanıcı bilgilendirmesi (Madde 13):** Kullanıcılar sistemle nasıl etkileşeceklerini, çıktıları nasıl yorumlayacaklarını anlayabilmeli.

**f) İnsan denetimi (Madde 14):** Sistem, doğal kişilerin etkili denetimini mümkün kılacak şekilde tasarlanmalı. Operatör müdahale edebilmeli, sistemi durdurabilmeli.

**g) Doğruluk, sağlamlık ve siber güvenlik (Madde 15):** Performans metrikleri belirlenir, dokümante edilir; adversarial saldırılara karşı dirençli olmalı.

**h) Uygunluk değerlendirmesi:** Sistemi pazara sunmadan önce uygunluk prosedürü tamamlanır. Çoğu sistem için iç kontrol yeterli; yüksek riskli biyometrik sistemler için bildirilmiş kuruluş (notified body) denetimi gerekir.

**i) AB Sicilinde kayıt:** Yüksek riskli sistemler AB veritabanına kaydedilir.

### 4) Şeffaflık Yükümlülüğü (Madde 50)

Yüksek riskli olmayan ama doğrudan insanlarla etkileşen AI sistemleri için:

- Kullanıcılar bir AI ile konuştuklarını bilmeli (chatbot)
- AI tarafından oluşturulan içerik (deepfake, sentetik görsel/ses) etiketlenmeli
- Duygu tanıma ve biyometrik kategorileme sistemleri kullanıcıyı bilgilendirmeli
- AI tarafından oluşturulan veya değiştirilen "kamu yararına ilgi" gerektiren metin, etiketlenmeli

## Genel Amaçlı AI Modelleri (GPAI)

Tüzük, GPAI modellerini ayrı bir kategori olarak ele alır (Madde 51-55). İki seviyeye ayrılır:

### Genel GPAI (tüm modeller)

- Teknik dokümantasyon
- Eğitim ve test sürecine ilişkin bilgilendirme (downstream sağlayıcılar için)
- Telif hakkı uyumu politikası
- Eğitim verisi içeriği özetinin yayımlanması

### Sistemik Riskli GPAI

**Eşik:** 10²⁵ FLOP üzerinde eğitim hesabı kullanılan modeller. Bu eşik, AI Office tarafından güncellenebilir.

Ek yükümlülükler:
- Standartlaştırılmış protokolle değerlendirme (state-of-the-art)
- Sistemik risk değerlendirmesi ve azaltma
- Ciddi olayların raporlanması
- Yeterli düzeyde siber güvenlik

## Düzenleyici Yapı

**AB AI Office:** Avrupa Komisyonu bünyesinde, Tüzük'ün uygulamasını koordine eder. GPAI denetiminden doğrudan sorumludur.

**AI Board:** Üye devlet temsilcilerinden oluşur, koordinasyon işlevi görür.

**Ulusal Otoriteler:** Her üye devlet, ulusal denetim otoritesi atar (mevcut veri koruma, ürün güvenliği veya yeni kurum olabilir).

**Bildirilmiş Kuruluşlar:** Belirli yüksek riskli sistemler için uygunluk değerlendirmesi yapan akredite kuruluşlar.

## Cezalar (Madde 99)

Üç farklı seviyede idari para cezası:

- **Yasak uygulamalar:** Dünya çapında yıllık cironun %7'si veya 35 milyon Euro (hangisi yüksekse)
- **Veri yönetişimi, dokümantasyon, şeffaflık vs. yükümlülüklerine aykırılık:** Cironun %3'ü veya 15 milyon Euro
- **Yanlış veya eksik bilgi sağlama:** Cironun %1'i veya 7.5 milyon Euro

KOBİ'ler için ceza üst limitleri yarıya indirilir.

## Türk Şirketleri İçin Pratik Notlar

1. **AB pazarına ulaşan her ürünün** (cloud servis, API endpoint, fiziksel ürün) Tüzük'e uyumu denetlenir.
2. **Avrupa'daki müşteri sayısı kritik:** AB'de yerleşik bir kullanıcıya hizmet veriliyorsa, Tüzük geçerli.
3. **Yetkili Temsilci atama:** AB'de yerleşik olmayan sağlayıcılar (Türk şirketleri dahil), AB'de yetkili bir temsilci atamak zorundadır (yüksek riskli sistemler için).
4. **CE işareti:** Yüksek riskli sistemler, Tüzük'e uygunluğu CE işareti ile gösterir.
5. **Türk AI yasa tasarısı paralelliği:** Türkiye'nin hazırlık aşamasındaki yasa tasarısı, EU AI Act'e büyük ölçüde paraleldir; iki mevzuata aynı anda uyum mümkün hale gelmektedir.

## Standartlar

CEN-CENELEC ve ISO/IEC, AI Act ile uyumlu harmonize standartlar geliştirmektedir. ISO/IEC 42001 (AI yönetim sistemi), ISO/IEC 23894 (AI risk yönetimi), ISO/IEC 23053 (AI yaşam döngüsü) öne çıkan standartlardır. Harmonize standartlara uyum, Tüzük'e uyum varsayımı yaratır (presumption of conformity).
