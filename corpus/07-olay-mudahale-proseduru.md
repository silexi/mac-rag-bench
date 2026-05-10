# Bilgi Güvenliği Olay Müdahale Prosedürü

> **Not:** Sentetik prosedür şablonu. Gerçek prosedürler ISO/IEC 27035 veya NIST SP 800-61 referansıyla kuruma özel hazırlanır.

## Amaç

Bu prosedür, kurumda meydana gelen bilgi güvenliği olaylarının (IT incident) tespiti, sınıflandırılması, müdahalesi, çözümü ve sonrası analizinin standart akışını tanımlar.

Hedefler:
- Olayın etkisini en aza indirmek
- Olayın süresini kısaltmak
- Düzeltici aksiyonları belgelemek
- Yasal bildirim yükümlülüklerini zamanında yerine getirmek
- Tekrar etmemesi için sistematik öğrenme sağlamak

## Tanımlar

- **Bilgi güvenliği olayı**: Bilgi varlıklarının gizlilik, bütünlük veya erişilebilirlik özelliklerine yönelik gerçekleşmiş, gerçekleşmek üzere olan veya şüphelenilen tehdit.
- **CSIRT** (Computer Security Incident Response Team): Olaya doğrudan müdahale eden teknik ekip.
- **Incident Manager**: Olayın tüm yaşam döngüsünden sorumlu yönetici. Genelde CISO'ya bağlı.
- **MTTR** (Mean Time To Resolve): Olayın tespit edilmesinden çözümüne kadar geçen ortalama süre.

## Olay Yaşam Döngüsü

NIST SP 800-61 Rev 2'ye paralel altı fazlı bir döngü uygulanır:

1. Hazırlık (Preparation)
2. Tespit ve Analiz (Detection and Analysis)
3. İçerme, Yok Etme ve Kurtarma (Containment, Eradication, Recovery)
4. Olay Sonrası Aktiviteler (Post-Incident Activity)
5. Sürekli iyileştirme (Continuous Improvement)
6. Eğitim ve Tatbikat

### Faz 1 — Hazırlık

Olay öncesi sürekli yürütülür. Çıktılar:
- Güncel asset envanteri ve kritiklik sınıflandırması
- Olası senaryolar için runbook'lar (bkz. SOC Runbook dokümanı)
- Yedekleme ve restore prosedürleri
- Forensic toolkit hazır
- Eskalasyon iletişim listesi (call tree) günlük güncel
- Yasal danışmanlık ve dış IR firmalarıyla retainer sözleşmeleri

### Faz 2 — Tespit ve Analiz

**Tespit kaynakları:**
- SIEM alarm
- Endpoint EDR alert
- Kullanıcı raporu
- Üçüncü taraf bildirimi (CERT, satıcı, ortak)
- Threat intelligence beslemeleri

**Analiz adımları:**
1. Alarm/raporu doğrula (true positive mi?)
2. Etki kapsamını belirle: hangi sistemler, hangi veri, kaç kullanıcı?
3. Saldırı vektörünü tespit et (mümkünse)
4. Olayı sınıflandır

**Olay sınıflandırma matrisi:**

| Seviye | Tanım | Örnek |
|---|---|---|
| Critical (P1) | İş süreçlerini kesintiye uğratır, kişisel veri ihlali içerir, regülatif bildirim gerektirir | Ransomware aktif, müşteri DB sızıntısı, Domain Admin compromise |
| High (P2) | Sınırlı operasyonel etki, hassas veri risk altında ama henüz sızmamış | Phishing kampanyası başarılı, malware yayılma riski |
| Medium (P3) | Sınırlı etki, kontrolde | Tek endpoint malware, hesap kilitleme spike |
| Low (P4) | Etki yok ya da çok sınırlı | Eski güvenlik açığı tarama bulgusu, FP |

### Faz 3 — İçerme, Yok Etme ve Kurtarma

**İçerme stratejileri:**
- **Kısa vadeli içerme**: Etkinin hemen durdurulması (örn: ağ izolasyonu, hesap devre dışı, IP block).
- **Sistem yedeği alma**: Sistemler kapatılmadan önce forensic image alınmalı.
- **Uzun vadeli içerme**: Daha kalıcı düzeltmeler (rebuild, patch, kural güncelleme).

**Yok etme:**
- Malware temizliği
- Backdoor'ların kapatılması
- Compromise edilmiş kimlik bilgilerinin sıfırlanması
- Etkilenen sistemlerin yeniden kurulması (preferably from clean image)

**Kurtarma:**
- Sistemin temiz halinin doğrulanması
- Kademeli olarak operasyona alma
- Yoğun monitoring (en az 30 gün)

### Faz 4 — Olay Sonrası Aktiviteler

**Olay raporu** (en geç olay kapanışından 7 gün sonra):
- Olayın özeti, zaman çizelgesi (timeline)
- Etki analizi (hangi sistemler, hangi veriler)
- Kök neden analizi (5 Whys, fishbone vb.)
- Yapılan müdahalenin değerlendirilmesi
- Düzeltici ve önleyici aksiyonlar
- Maliyet analizi (mümkün ise)

**Lessons Learned toplantısı**: 14 gün içinde tüm CSIRT ekibi ile yapılır. Hedefi suçlama değil, süreç iyileştirme.

## Roller ve Sorumluluklar

| Rol | Sorumluluklar |
|---|---|
| CISO | Genel olay yönetimi, üst yönetim iletişimi, hukuk koordinasyonu |
| Incident Manager | Olay bazlı koordinatör; her P1/P2 olay için atanır |
| CSIRT Lead | Teknik müdahale ekibinin lideri |
| SOC Analist | Tespit, triage, ilk yanıt |
| Detection Engineer | IOC'lerin SIEM'e işlenmesi, kural oluşturma |
| Forensic Analyst | Kanıt toplama, derin analiz |
| IT Operasyon | Sistem işlemleri (izolasyon, restore vb.) |
| Hukuk Müşaviri | KVKK, sözleşme, regülatif yükümlülükler |
| HR | İç tehdit durumlarında, çalışan ile iletişim |
| Halkla İlişkiler | Dış iletişim (basın, müşteri) — sadece CISO/CEO onayıyla |

## Yasal ve Regülatif Bildirimler

### KVKK Bildirimi (Kişisel Veri İhlali Halinde)

KVKK Madde 12/5: Veri sorumlusu, kişisel verilerin kanuni olmayan yollarla başkaları tarafından elde edildiği durumda, **en kısa sürede ve en geç 72 saat içinde** Kurul'a bildirim yapmakla yükümlüdür.

Süre, ihlalin tespit edildiği andan başlar (gerçekleştiği değil).

Bildirim formu Kurul'un sitesinde mevcuttur ve şu alanları içerir:
- İhlalin tarihi ve saati
- Tespit eden veya bildiren kişi/birim
- İhlalin niteliği (siber saldırı, fiziksel kaybetme, yetkisiz erişim vs.)
- Etkilenen kişi sayısı (yaklaşık)
- Etkilenen veri kategorileri (özel nitelikli var mı?)
- Olası sonuçlar
- Alınan ve alınacak tedbirler
- İletişim noktası

### Sektörel Bildirimler

Bankacılık (BDDK):
- BDDK'ya 24 saat içinde bildirim
- BTK'ya kritik altyapı kapsamındaysa bildirim
- TCMB ödeme sistemleri etkilendiyse bildirim

Telekomünikasyon (BTK):
- BTK'ya 24 saat içinde bildirim (eski mevzuat)
- Kullanıcılara 72 saat içinde bilgilendirme

Sigorta (SEDDK):
- Sigortacılık verileri etkilendiyse bildirim

### Müşteri / İlgili Kişi Bildirimi

KVKK Madde 12/5 uyarınca, kişisel veri ihlalinde yüksek risk altındaki ilgili kişilere de bilgi verilir. Bildirim şartı: ihlal "ilgili kişinin haklarını ve özgürlüklerini etkileyebilecek" nitelikte ise.

Bildirim, açık ve net dille yapılmalı:
- İhlalin niteliği
- Olası sonuçlar
- Alınan tedbirler
- İlgili kişinin alabileceği önlemler

## Yedekleme Sırasında Olay Müdahalesi

Eğer olay restore edilen yedeklerin de etkilenmiş olduğu şüphesi taşıyorsa:

1. Yedekleri restore etmeden önce, yedeğin de compromise edildiğine dair işaret olup olmadığını forensic ekiple birlikte değerlendir.
2. Backup'ın zaman damgası, olaydan ne kadar önce alındı?
3. Yedekteki dosyalar üzerinde malware/IOC taraması yap.
4. "Clean" olarak değerlendirilen en eski yedeği seç.

Ransomware durumunda, "ödememek" politikası temel kuraldır. İstisnai durumlar yalnızca CEO ve hukuk onayıyla, yetkili otoritelerin görüşü alınarak değerlendirilir.

## Tatbikat ve Eğitim

- Yıllık masa başı tatbikat (tabletop exercise) — tüm CSIRT ekibi
- Yıllık teknik tatbikat (purple team egzersizi)
- Yarıyıllık IR runbook gözden geçirmesi
- İki yılda bir bağımsız IR olgunluk değerlendirmesi (3rd party)

Yeni göreve başlayan SOC analistleri 4 hafta içinde temel IR eğitimini tamamlamalı; CSIRT üyeleri 8 hafta içinde shadow-IR stajı yapmalıdır.

## Metrikler

Aylık raporlanır:
- Toplam olay sayısı (sınıf bazında)
- MTTR (sınıf bazında)
- MTTD (Mean Time To Detect)
- KVKK 72-saat bildirim süresine uyma oranı (%)
- False positive oranı
- Aynı kök nedenle tekrar eden olay sayısı

Hedef değerler:
- MTTR (P1): 4 saat
- MTTR (P2): 24 saat
- MTTD (P1): 30 dakika
- KVKK bildirim uyumu: %100
