# SOC Runbook Şablonu — Olay Müdahale Akışları

> **Not:** Bu doküman, SOC operasyonları için sentetik bir runbook örneğidir. Gerçek runbook'lar kuruma özel detaylar (IP aralıkları, hesap isimleri, eskalasyon kanalları) içermelidir.

## Genel Akış

Tüm L1 ve L2 SOC analistleri, alarm aldıklarında aşağıdaki dört adımlı akışı izler:

1. **Ön doğrulama** (Triage): Alarmın gerçek mi yoksa false positive mi olduğunu hızlıca değerlendir.
2. **Bağlam toplama** (Enrichment): Asset, kullanıcı, tehdit istihbaratı verilerini bir araya getir.
3. **Sınıflandırma** (Classification): MITRE ATT&CK tekniği ve önem seviyesi belirle.
4. **Aksiyon** (Action): İçerme, kontrol veya eskalasyon adımlarını uygula.

Her alarm için hedef ortalama yanıt süreleri (MTTR):
- Critical: 15 dakika
- High: 30 dakika
- Medium: 2 saat
- Low: 8 saat

## Phishing Şüphesi (Senaryo 1)

**Tetikleyici alarmlar:**
- Şüpheli URL'ye tıklama (ProxyBeam veya benzeri tespit)
- Eposta gateway'inde "phishing-suspect" etiketi
- Kullanıcı manuel raporu (helpdesk üzerinden)

**Triage adımları:**

1. Hedef URL'yi VirusTotal ve internal threat intel'de sorgula.
2. Tıklayan kullanıcının son 24 saatlik aktivitesine bak (Endpoint, Authentication, DLP logları).
3. URL'nin saatlik tıklanma sayısı 5'in üzerindeyse, kampanya olarak işaretle.

**Bağlam toplama:**

- Eposta header'ı: göndereci IP, SPF/DKIM/DMARC durumu
- Eposta gövdesi: payload var mı, link analizi (final URL, redirect zinciri)
- Hedef kullanıcı: bölüm, role-based access kapsamı, son login coğrafyası
- Aynı gönderici/template'le başka kime gitti?

**Aksiyon:**

| Sınıf | Aksiyon |
|---|---|
| Confirmed phishing | URL'yi proxy/DNS'te blokla, etkilenen mailbox'larda search-and-purge, parola sıfırlama, MFA force re-enroll |
| Phishing kampanyası (10+ kullanıcı) | Critical eskalasyon, IR ekibi devreye, eposta gateway kuralı güncelle, user awareness mailing |
| False positive | Whitelist kuralı oluştur, alarm tuning ticket aç |

**Eskalasyon kriteri:** Eğer kullanıcı kimlik bilgilerini girdiyse veya endpoint'te dropper indirdiyse, hemen IR Lead'e (Müdür+) ve etkilenen birim yöneticisine bildir.

## Şüpheli Yetki Yükseltme (Senaryo 2)

**Tetikleyici alarmlar:**
- Windows Event ID 4672 (yeni privileged logon) bilinmeyen hesap için
- Yeni hesabın Domain Admins / Enterprise Admins grubuna eklenmesi
- sudo/su komutlarının saatlik anormal artış göstermesi
- Service account'ların interactive logon kullanması

**Triage adımları:**

1. Aksiyon zincirini kim başlattı? (Audit log)
2. Aksiyon, change management ticket'ına bağlı mı?
3. Kullanıcı, normal mesai saatleri dışında mı işlem yapıyor?

**Bağlam toplama:**

- Asset'ın kritiklik seviyesi (CMDB)
- Hesabın geçmiş davranış profili (UEBA, varsa)
- Beraberinde gelen process'ler (Process Tree)
- Network bağlantıları (Lateral Movement göstergeleri)

**Aksiyon:**

| Durum | Aksiyon |
|---|---|
| Onaylı change | Notu logla, alarm kapat, oluşmuş erişimleri dokümante et |
| Yetki yükseltme + lateral movement göstergesi | Critical, IR ekibi, hesabı devre dışı bırak (hemen), endpoint izole et, memory dump al |
| Belirsiz | Hesap sahibinin yöneticisini ara (telefonla), aksiyonu doğrulat, 1 saat içinde karara bağla |

**Önemli not:** Domain Controller'larda yetki yükseltme alarmları **her zaman** Critical olarak işlenir, bekletilmez.

## Veri Sızıntısı Şüphesi (Senaryo 3)

**Tetikleyici alarmlar:**
- DLP'de büyük dosya transferi (>500MB tek seferde, dış destination)
- Anormal SaaS kullanımı (kişisel cloud storage'a upload)
- Database export'unun tipik hacmin 10 katı olması
- USB write event'i + hassas veri etiketli dosya

**Triage adımları:**

1. Transferin gerçekten gerçekleştiğini doğrula (DLP "block" değil "monitor" mode olabilir).
2. Veri sınıflandırması (Hassas / İç / Genel) ne?
3. Transferi yapan kullanıcının görevi bu veriye erişimi gerektiriyor mu?

**Bağlam toplama:**

- Veri kaynağı sistem (örn: ERP, CRM, dosya sunucusu)
- Hedef destination (cloud, USB, dış e-posta)
- Transfer süresi ve hacmi
- Kullanıcının son 30 gündeki davranış paterni
- HR sistemi: kullanıcı işten çıkış sürecinde mi?

**Aksiyon:**

| Durum | Aksiyon |
|---|---|
| Onaylı iş gereği transferi | Notu logla, kapat |
| Şüpheli + iç tehdit göstergesi | High eskalasyon, hesabı askıya al, HR ve hukuk müşaviri bilgilendir, forensic snapshot al |
| Açık veri sızıntısı | Critical, KVKK 72-saat bildirim saati başlat, IR Lead, CISO, hukuk |

**KVKK uyumu:** Eğer sızıntıda kişisel veri varsa, KVKK Madde 12/5 uyarınca **72 saat içinde** Kurul'a bildirim yapılması gerekir. Bu sürenin başlangıcı, ihlalin tespit edildiği andır.

## Şüpheli PowerShell Aktivitesi (Senaryo 4)

**Tetikleyici alarmlar:**
- Encoded PowerShell komutu (-EncodedCommand bayrağı)
- Suspicious ParentProcess (excel.exe, winword.exe → powershell.exe)
- DownloadString / IEX kullanımı
- Empire / Cobalt Strike / Sliver beacon imzaları

**Triage adımları:**

1. Komutun decoded halini ele al — ne yapıyor?
2. Process tree: nereden başladı?
3. Network bağlantıları: dış C2 endpoint'i var mı?

**Aksiyon:**

| Durum | Aksiyon |
|---|---|
| Confirmed C2 / beacon | Critical, host izolasyonu, full forensic, IOC'leri SIEM/EDR'a yay |
| Lokal exec, payload yok | High, host'u taramaya al, kullanıcıyı sorgula |
| Admin tool kullanımı (BloodHound, Mimikatz) | Onaylı pen-test mi? Doğrula. Değilse Critical |

**Önemli IOC kategorileri:**
- C2 IP/domain'leri
- File hash'leri (SHA-256)
- Beacon timing pattern'leri
- User-agent string'leri

## Eskalasyon Matrisi

| Seviye | Kim | Nasıl |
|---|---|---|
| L1 (analist) | Vardiya lideri | Slack #soc-shift |
| L2 (kıdemli analist) | SOC Manager | Telefon + Slack |
| L3 (IR / detection eng.) | CISO + Hukuk | Telefon — yazılı takip 1 saat içinde |
| Üst yönetim | CIO/CEO | Yazılı brifing — CISO koordinasyonunda |

## False Positive Yönetimi

Her FP, "alarm tuning" ticket'ı açılarak detection rule'a geri beslenmelidir. Bir alarm 3 hafta içinde 5'ten fazla kez FP olarak işaretlenmişse, kuralın gözden geçirilmesi zorunludur.

FP oranı ölçümü:
- Hedef: %20'den az
- Eşik: %35 üzeri = kural askıya alınır, detection engineering'e tasarım gözden geçirme görevi açılır

## Müşteri/Tenant İletişimi (MSSP bağlamı)

MSSP olarak hizmet veriyorsak, müşteri SLA'sındaki bildirim süreleri:

- Critical: 15 dk içinde telefon, 30 dk içinde resmi yazılı bildirim
- High: 30 dk içinde Slack/teams, 1 saat içinde resmi yazılı
- Medium: 2 saat içinde resmi yazılı
- Low: Günlük raporda

Bildirim formatı standardize edilmiştir (template T-001) ve şu alanları içerir: olay özeti, etkilenen sistemler, alınan aksiyonlar, müşteriden beklenen aksiyonlar, takip noktaları.
