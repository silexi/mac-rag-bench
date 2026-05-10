# Türkiye Yapay Zeka Yasa Tasarısı — Özet ve Yorum

> **Not:** Bu doküman sentetik bir özettir. Türk AI mevzuatı henüz tasarı aşamasındadır ve hızla gelişmektedir; resmi kaynaklar için TBMM ve Cumhurbaşkanlığı Dijital Dönüşüm Ofisi yayınlarına bakınız.

## Bağlam

Türkiye'nin yapay zeka mevzuat çalışmaları, AB AI Act'in 2024 yılında kabul edilmesinin ardından hız kazanmıştır. **Cumhurbaşkanlığı Ulusal Yapay Zeka Stratejisi 2021-2025** belgesi temel politika çerçevesini ortaya koymuş, ardından 2025-2026 döneminde ayrıntılı bir kanun tasarısı çalışması başlatılmıştır.

Tasarı çalışması üç temel kaynaktan beslenmektedir:
- AB AI Act (Yasa No. 2024/1689)
- OECD AI Principles (2019)
- Türkiye'nin mevcut KVKK, Tüketicinin Korunması Kanunu ve Elektronik Ticaret Kanunu çerçevesi

## Temel ilkeler

Tasarının taslak metninde öne çıkan ilkeler:

1. **İnsan denetimi ve hesap verebilirlik**: AI sistemleri, kritik karar süreçlerinde nihai sorumluluğun gerçek kişide kalmasını sağlayacak şekilde tasarlanmalıdır.
2. **Şeffaflık ve açıklanabilirlik**: Yüksek riskli sistemler için karar gerekçelerinin sunulabilir olması zorunluluğu.
3. **Adillik ve ayrımcılık yasağı**: Eğitim verisi ve modelin çıktıları için bias değerlendirmesi.
4. **Mahremiyet ve veri güvenliği**: KVKK ile uyumlu veri işleme.
5. **Güvenilirlik ve sağlamlık**: Adversarial saldırılara dayanıklılık, çıktı kalitesi.
6. **Sürdürülebilirlik**: Enerji ve hesap kaynakları açısından verimlilik.

## Risk sınıflandırması

Tasarı, AB AI Act'e benzer dört seviyeli risk yaklaşımı önermektedir:

### Yasak uygulamalar (kullanılamaz)

- **Manipülatif AI**: Bilinçaltı tekniklerle kullanıcının iradesini önemli ölçüde bozan sistemler.
- **Sosyal puanlama**: Kamu otoriteleri tarafından bireylerin geniş kapsamlı sosyal davranışlarına dayalı puanlama.
- **Gerçek zamanlı uzaktan biyometrik kimlik tespiti**: Sınırlı istisnalar dışında kamuya açık alanlarda.
- **Duygu tanıma**: Eğitim ve işyerinde, sınırlı istisnalar dışında.
- **Kestirim amaçlı polislik**: Yalnızca profilleme veya kişilik özelliklerine dayalı.

### Yüksek riskli sistemler

Aşağıdaki alanlarda kullanılan AI sistemleri yüksek riskli sayılır:

- Kritik altyapılar (enerji, ulaşım, su)
- Eğitim ve mesleki eğitim (sınav değerlendirme, kabul kararları)
- İstihdam (CV elemesi, performans değerlendirme, terfi)
- Temel kamu ve özel hizmetlere erişim (kredi puanlama, sigorta, sosyal yardımlar)
- Kolluk faaliyetleri (delil değerlendirme, suç riski tahmini)
- Göç ve sınır kontrolü
- Adalet sistemine destek (hâkim ve savcılara karar destek)
- Demokratik süreçler (seçim sistemleri, kampanya araçları)

Yüksek riskli sistemler için zorunlu yükümlülükler:
- Risk yönetim sistemi
- Veri yönetişimi (eğitim verisinin kalitesi, temsil edilebilirliği)
- Teknik dokümantasyon
- Loglama yetenekleri
- Şeffaflık ve kullanıcı bilgilendirmesi
- İnsan denetimi tasarımı
- Doğruluk, sağlamlık, siber güvenlik
- Uygunluk değerlendirmesi
- AI sistem siciline kayıt

### Sınırlı riskli sistemler

Şeffaflık yükümlülüğü asgaridir. Örnekler:
- Sohbet botları (kullanıcının bir AI ile konuştuğunu bilmesi gerekir)
- Deepfake (içeriğin sentetik olduğunun açıklanması)
- Duygu tanıma (yasak alanlar dışında, ilgilinin bilgilendirilmesi)
- Biyometrik sınıflandırma (yasak alanlar dışında)

### Asgari riskli sistemler

Yükümlülük yoktur ya da minimaldir. Örnekler: spam filtresi, AI destekli oyun, basit öneri sistemleri.

## Genel amaçlı yapay zeka modelleri (GPAI)

Tasarı, büyük dil modelleri ve diğer genel amaçlı modeller için ayrı bir yükümlülük seti önermektedir:

- Teknik dokümantasyon
- Eğitim verisi özeti (telif hakkı uyumu için)
- Politikalar (örneğin, telif yasalarına uyum)
- Sağlayıcının iletişim bilgileri ve şikayet mekanizması

**Sistemik risk eşiği**: 10²⁵ FLOP üzerinde eğitim hesabı kullanan modeller "sistemik riskli" sayılır ve ek yükümlülüklere tabi olur:
- Adversarial test
- Sistemik risk değerlendirmesi
- Olay raporlama
- Siber güvenlik korumaları

## Düzenleyici otorite

Tasarı, **Türkiye Yapay Zeka Otoritesi** (kısaca TYZO) adında yeni bir kurum oluşturmayı öngörmektedir. TYZO'nun görevleri:

- Uygunluk değerlendirme süreçlerinin denetlenmesi
- Sicil tutma
- Sektör rehberleri yayımlama
- Cezai yaptırımların uygulanması
- KVKK ile koordinasyon
- AB ve uluslararası muadil otoritelerle işbirliği

Alternatif tasarı görüşlerinde, TYZO yerine mevcut kurumlardan birinin (örneğin Bilgi Teknolojileri ve İletişim Kurumu) bu işlevi üstlenmesi de tartışılmaktadır.

## Cezai yaptırımlar

Tasarının taslak metnindeki ceza skalası (büyük ölçüde AB AI Act ile uyumlu, ancak Türk lirası bazında):

- Yasak uygulamalar: dünya çapında yıllık cironun %7'sine veya 1 milyar TL'ye kadar (hangisi yüksekse)
- Yüksek riskli sistem yükümlülüklerinin ihlali: cironun %3'üne veya 500 milyon TL'ye kadar
- Yanlış veya yanıltıcı bilgi sağlama: cironun %1'ine veya 200 milyon TL'ye kadar

Cezalar uygulanırken işletmenin büyüklüğü, ihlalin niteliği ve süresi dikkate alınır.

## KVKK ile ilişki

Tasarı, KVKK ile birlikte uygulanır. AI sistemleri kişisel veri işlediğinde, KVKK yükümlülükleri (aydınlatma, açık rıza, veri minimizasyonu) tam olarak geçerlidir. Tasarı, KVKK'yı ek olarak güçlendirir, hafifletmez.

Bazı kesişim noktaları:
- **Otomatik karar verme**: KVKK Madde 11 zaten otomatik sistemlerin sonuçlarına itiraz hakkı tanır; AI yasası bu hakkı genişletir.
- **Eğitim verisi**: Kişisel veri içeren eğitim setleri için KVKK kapsamında işleme hukuki sebebi gerekir.
- **Vector store ve unutulma hakkı**: Embedding'lerin kişisel veri sayılıp sayılmadığı tartışmalıdır; tasarı bu konuda netlik getirme niyetindedir.

## Etki değerlendirmesi

Yüksek riskli sistemler için tasarı, **Temel Hak Etki Değerlendirmesi** (THED) zorunluluğu öngörür. THED içeriği:

- Sistemin amacı, kullanım bağlamı, etkilenen kişi grupları
- Olası riskler (ayrımcılık, mahremiyet, kişi özgürlüğü vs.)
- Risk azaltma tedbirleri
- İnsan denetim tasarımı
- Yıllık güncelleme

THED, sistemi devreye almadan önce tamamlanmalı ve TYZO denetimine açık tutulmalıdır.

## Sektörel düzenlemeler

Tasarı, çerçeve nitelikte olup sektörel mevzuatla tamamlanması beklenir:
- Sağlıkta AI: Sağlık Bakanlığı yönetmelikleri
- Bankacılıkta AI: BDDK düzenlemeleri (ML-based credit scoring rehberleri zaten var)
- Sigortada AI: SEDDK yönergeleri
- Eğitimde AI: MEB ve YÖK düzenlemeleri

## Geçiş süreleri

Tasarı yürürlüğe girdikten sonra geçiş süreleri:
- Yasak uygulamalar: 6 ay sonra zorunlu
- Yüksek riskli sistem yükümlülükleri: 24 ay sonra zorunlu
- GPAI yükümlülükleri: 12 ay sonra zorunlu
- Sicil kaydı: 18 ay sonra zorunlu

Mevcut sistemler için "grandfathering" hükümleri bulunmakta olup, ancak yüksek riskli sistemlerin önemli güncellemelerinde tam uyum aranır.
