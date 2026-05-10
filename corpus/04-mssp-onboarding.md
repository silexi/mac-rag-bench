# MSSP Müşteri Onboarding Prosedürü

> **Not:** Sentetik MSSP onboarding prosedürü. Gerçek prosedürler kuruma ve müşteri tipine göre özelleştirilir.

## Genel Akış

Yeni bir müşterinin SOC servislerine onboarding'i, dört fazda gerçekleştirilir:

1. **Faz 0 — Sözleşme ve Discovery** (1-2 hafta)
2. **Faz 1 — Log Source Onboarding** (2-4 hafta)
3. **Faz 2 — Baseline ve Tuning** (3-6 hafta)
4. **Faz 3 — Tam Operasyona Geçiş** (geçişten sonra ilk 30 gün hyper-care)

Toplam typical süre: 8-12 hafta. Kompleks ortamlarda (hibrit, çok-bölgeli, regülatif gereksinimleri yoğun) 16+ hafta.

## Faz 0 — Sözleşme ve Discovery

### Amaç

Hizmet kapsamını netleştirmek, teknik discovery'yi tamamlamak, sözleşme ve SLA'yı imzalamak.

### Çıktılar

- Statement of Work (SoW) imzalı
- SLA matrisi onaylı
- Master Service Agreement (MSA) yürürlükte
- Veri İşleme Sözleşmesi (KVKK kapsamında, MSSP'nin veri işleyen sıfatıyla)
- Initial Asset Inventory taslağı
- RACI matrisi tamamlanmış

### Kritik Discovery Soruları

| Konu | Sorular |
|---|---|
| Ortam | On-prem, cloud (AWS/Azure/GCP), hibrit, multi-cloud? |
| Mevcut SIEM | Var mı, hangi ürün, kullanıcı sayısı, mevcut kural sayısı? |
| Asset envanteri | Toplam endpoint, sunucu, network device sayısı |
| Kullanıcı sayısı | AD/Entra ID kullanıcı sayısı, privileged user oranı |
| Regülatif gereksinimler | KVKK, ISO 27001, PCI-DSS, BDDK, EBA, sektör spesifik |
| Mevcut güvenlik araçları | EDR, NDR, DLP, IAM, CASB, SOAR durumu |
| 7/24 mi 8/5 mi? | İstenen kapsam |

### KVKK ve Veri Akışı

Sözleşme aşamasında, MSSP'nin müşteri verilerinin (özellikle log içeriklerinin) işlenmesine ilişkin yasal çerçeve netleştirilir:

- **Veri sorumlusu**: Müşteri
- **Veri işleyen**: MSSP
- **İşleme amacı**: Bilgi güvenliği olay tespiti ve müdahale
- **Veri kategorileri**: Sistem logları, network meta-data, kullanıcı kimlik bilgileri (event içinde geçtiği kadar), gerektiğinde tam paket yakalama
- **Saklama süresi**: SoW'da belirtilir; tipik 6-24 ay aralığı
- **Yurt dışına aktarım**: Eğer cloud MSSP altyapısı kullanılıyorsa, KVKK Madde 9 uyumu zorunlu

## Faz 1 — Log Source Onboarding

### Hedef

Müşteri ortamından SOC platformuna (genelde QRadar veya benzeri SIEM) log akışının kurulması, validasyonu ve normalize edilmesi.

### Tipik Log Source Listesi

**Öncelik 1 (ilk hafta):**
- Active Directory / Entra ID (kimlik olayları)
- Endpoint security (EDR, antivirüs)
- Firewall (perimeter ve internal segmentation)
- Authentication systems (RADIUS, SSO/IdP)
- DHCP ve DNS sunucuları

**Öncelik 2 (2-3. hafta):**
- VPN concentrator'lar
- Proxy / web gateway
- Eposta gateway
- DLP
- Privileged Access Management (PAM)

**Öncelik 3 (3-4. hafta):**
- Application logs (özellikle web app, API gateway)
- Database audit logs (kritik DB'ler)
- Cloud platformları (CloudTrail, Azure Activity Log, GCP Audit Logs)
- SaaS logları (M365, Google Workspace, Salesforce)
- IoT / OT (uygulanabiliyorsa)

### Her Log Source için Yapılacaklar

1. **Connector seçimi**: Native, Syslog, API tabanlı, file-based?
2. **Bağlantı testi**: Sample event SIEM'e ulaşıyor mu?
3. **Parsing doğrulaması**: Önemli alanlar (source IP, user, action, outcome) doğru parse ediliyor mu?
4. **Time sync**: NTP düzgün mü, timezone doğru mu?
5. **EPS ölçümü**: Saatlik ve günlük EPS profili çıkarıldı mı?
6. **DLP kontrolü**: Gönderilen log'larda gereğinden fazla PII var mı?

### EPS Beklenti Tablosu (yaklaşık)

| Log Source | Kullanıcı/asset başına EPS |
|---|---|
| AD authentication | 0.05 - 0.2 |
| EDR endpoint | 0.5 - 2 |
| Firewall (kural başına) | 1 - 50 |
| Web proxy (kullanıcı başına) | 0.2 - 1 |
| DNS (kullanıcı başına) | 1 - 5 |
| Email gateway | 0.01 - 0.05 |

### Veri Hijyeni

İlk hafta sonunda log source'lardan gelen verinin sağlık kontrolü yapılır:

- Volume: Beklenen aralıkta mı?
- Eksik alan oranı: %5'in altında mı?
- Duplicate event oranı: %1'in altında mı?
- Geç gelen event oranı (ingestion lag): %10'un altında mı?
- Saatlik volume sapması (anomali): Standart sapma 3'ün üzerinde değişim varsa raporlanır.

## Faz 2 — Baseline ve Tuning

### Hedef

Müşteri ortamı için "normal" davranış profili oluşturmak, default detection kurallarını ortama göre tune etmek, false positive oranını kabul edilebilir seviyeye indirmek.

### Süreç

1. **İlk 2 hafta**: Tüm default kurallar `monitor only` modda. Alarm üretilse de aksiyon alınmaz, ama log'lanır.
2. **3. hafta**: FP oranı %30'un üzerindeki kurallar tuning'e alınır. Tipik tuning aksiyonları:
   - Whitelist: Bilinen iş süreçleri için exclusion
   - Threshold ayarı: Eşiklerin müşteri ortamına uyarlanması
   - Time-based exception: Mesai dışı veya bakım pencereleri için
3. **4-5. hafta**: Müşteriye-özel kurallar yazılır:
   - Yüksek değerli asset'lara erişim
   - Kritik kullanıcı (örn. CFO, CEO) anormal aktivite
   - Sektör spesifik (örn. bankacılıkta SWIFT terminal anomali)
4. **6. hafta**: Tüm kurallar `production` moda geçirilir.

### Müşteri ile Haftalık Buluşma

Faz 2 boyunca her hafta müşteri ile 30 dk buluşma:

- O haftaki alarm istatistikleri (top 10 by volume, top 10 by criticality)
- FP analizleri ve tuning aksiyonları
- Yeni log source'lar veya değişiklikler
- Müşteri tarafından bildirilmesi gereken planlanan değişiklikler

## Faz 3 — Tam Operasyona Geçiş

### Hyper-Care Periyodu (ilk 30 gün)

- Günlük standup (10 dk, kısa)
- Vardiya hand-off'larında müşteri özelinde kritik notlar
- Eskalasyon path'i her vardiyada doğrulanır
- L1 ve L2 analistler için müşteri-özelinde quick-reference kart hazırlanır

### Hyper-Care Sonrası

Standart operasyon moduna geçilir:
- Aylık servis raporu
- Üç aylık business review
- Yıllık tabletop egzersizi
- Detection coverage assessment (her 6 ayda bir)

## SLA Tanımları (Standart)

| Metrik | Hedef | Ölçüm Periyodu |
|---|---|---|
| Alarm validation süresi (Critical) | 15 dakika | Aylık ortalama |
| Alarm validation süresi (High) | 30 dakika | Aylık ortalama |
| MTTR (Critical) | 4 saat | Aylık ortalama |
| Yanlış alarm bildirim oranı (FN) | %1'in altında | Çeyreklik |
| Servis erişilebilirliği | %99.9 | Aylık |
| Aylık raporun teslim tarihi | Her ayın 5'i | -- |

SLA ihlali, servis kredisi (kontratta belirtilen oranda) veya müşteri-özel düzeltici plan ile telafi edilir.

## Çıkış (Offboarding) Prosedürü

Sözleşme bitiminde:
- 30 gün öncesinde resmi bildirim
- Veri transferi planı (eğer müşteri kendi SIEM'ine geçiyorsa)
- Tüm müşteri verilerinin imhası (sözleşmede belirtilen sürede; tipik 90 gün)
- İmha sertifikası teslim
- Bilinçli erişim haklarının sonlandırılması
- Detection rule kütüphanesinin müşteriye teslimi (sözleşmede varsa)

KVKK Madde 7 (silme/yok etme) yükümlülüğü çerçevesinde, MSSP saklanan tüm logları belirtilen süre içinde imha eder ve bunu yazılı olarak müşteriye bildirir.
