# Yapay Zeka ve KVKK Kesişimi — Pratik Rehber

> **Not:** Bu doküman, kurumsal AI projelerinde KVKK uyumu için pratik notlar derlemesidir. Hukuki danışmanlığın yerini tutmaz; KVK Kurumu kararlarını ve hukuk müşaviri görüşünü mutlaka alınız.

## Temel Soru: AI'da Kişisel Veri Ne Zaman İşlenir?

AI sistemlerinde kişisel veri işleme dört kritik aşamada gerçekleşir:

1. **Eğitim verisi**: Model eğitilirken kullanılan veride kişisel veri olabilir.
2. **Embedding ve vector store**: İçeriği embed edilen dokümanlarda kişisel veri varsa, embedding'lere de yansır.
3. **Inference (çıkarım)**: Kullanıcının prompt'unda veya RAG'da getirilen bağlamda kişisel veri olabilir.
4. **Output ve loglama**: Modelin ürettiği çıktıda kişisel veri "halüsinasyon" olarak çıkabilir; sistem logları kullanıcı sorgularını saklar.

Her aşama, KVKK kapsamında ayrı yükümlülükler doğurur.

## Eğitim Verisi ve KVKK

### Hukuki Sebep

Kişisel veri içeren bir veri seti ile AI modeli eğitmek, KVKK Madde 5/6 kapsamında bir hukuki sebebe dayanmalıdır. Tipik seçenekler:

- **Açık rıza** (Madde 5/2-a): Veri öznelerinden eğitim için açık rıza alınması. Pratikte güçtür çünkü çoğu zaman veriler önceden başka bir amaç için toplanmıştır.
- **Sözleşmenin kurulması veya ifası** (Madde 5/2-c): Çoğu eğitim senaryosu için zayıf bir gerekçe.
- **Veri sorumlusunun meşru menfaati** (Madde 5/2-f): Açık rıza alınamadığı durumlarda en sık başvurulan gerekçe. Ancak veri öznesinin temel hak ve özgürlükleri aleyhine olmamak şartıyla. **Meşru menfaat değerlendirmesi (LIA)** dokümante edilmelidir.

### Pratik Tedbir Setleri

1. **Veri minimizasyonu**: Eğitim için gerçekten gerekli olan minimum veri kullanılır. PII alanları (isim, TC kimlik, telefon vs.) eğitim öncesi temizlenir veya pseudonymize edilir.
2. **Anonim hale getirme**: Eğer veri **gerçekten** anonim hale getirilebiliyorsa (geri tersine mühendislikle kişiyi tanımlamak imkansız hale getirilirse), KVKK kapsamı dışına çıkar. Ancak KVK Kurumu, anonimleştirme iddialarını dikkatli inceler; k-anonymity gibi metrikler tek başına yeterli görülmeyebilir.
3. **Synthetic veri**: Gerçek veriden üretilmiş, gerçek bir kişiye geri çekilemez sentetik veri kullanımı tercih edilir.

### Hassas Kategori (Özel Nitelikli) Veri

Sağlık, biyometrik, etnik köken, dini inanç gibi özel nitelikli veriler eğitim setinde varsa, KVKK Madde 6'nın çok daha katı koşullarına tabi olunur. Açık rıza dışında çoğu meşru menfaat gerekçesi geçersizdir.

## RAG ve Embedding'in KVKK Statüsü

### Embedding Kişisel Veri midir?

Bu, henüz tartışmalı bir alandır. İki yaklaşım var:

**Yaklaşım 1 — Embedding kişisel veridir:** Eğer embedding, geri çevrilebilir veya en azından içeriğin tanımlanabilir bir kişiye atfedilebileceği bir vektördür ise, kişisel veri sayılır. KVK Kurumu ve Avrupa Veri Koruma Kurulu (EDPB) bu yaklaşıma yakın görünmektedir.

**Yaklaşım 2 — Embedding teknik bir gösterim olup, doğrudan kişisel veri değildir:** Eğer embedding'den orijinal metin geri çıkarılamıyorsa, kişisel veri tanımının dışında kalır. Bu yaklaşım daha az destekçi bulmaktadır.

**Pratik karar:** Embedding'leri kişisel veri olarak ele almak, hem hukuki risk hem teknik gerçekçilik açısından doğrudur. Vector inversion saldırılarının literatürde gösterilmiş olması, embedding'lerin gerçekten kişiyi açığa çıkarabileceğini gösterir.

### Unutulma Hakkının Vector Store'da Uygulanması

KVKK Madde 7 ve Madde 11/e uyarınca, ilgili kişi verilerinin silinmesini talep edebilir. Vector store'da bu nasıl uygulanır?

1. **Doğrudan silme**: Etkilenen dokümanlardan üretilen tüm embedding kayıtları, vector store'dan silinir. Modern vector store'lar (Qdrant, Weaviate, Milvus) metadata-based filtering ile bunu destekler.
2. **Yeniden ingest**: Kaynak dokümandan PII'lar temizlenip yeniden embed edilir.
3. **Sertifikasyon**: Silme işleminin tamamlandığı yazılı olarak (gerekirse forensic log ile) belgelenir.

### Pratik Mimari Önerileri

- **Metadata'da kaynak referansı tut**: Her embedding'in hangi dokümandan geldiği metadata olarak saklanmalı. Silme talebinde bu metadata üzerinden filtre yapılır.
- **Retention TTL**: Eski embedding'ler için otomatik silme politikası tanımla.
- **Re-embedding pipeline**: Kaynak doküman güncellendiğinde, eski embedding'ler silinip yenisi üretilmeli (yoksa "outdated personal data" sorunu doğar).

## Prompt ve LLM Logları

### Prompt'lar Kişisel Veri Olabilir mi?

Çoğu zaman evet. Kullanıcılar, asistanın anlamasını isterken kişisel veri girer:

- "Bartu Kılıç adlı çalışanın izin durumunu söyler misin?"
- "Müşteri 12345678901 (TC) son sipariş geçmişini özetle"
- "Şu hastanın tahlil sonuçları normal mi?"

Bu prompt'lar log'lanırsa, kişisel veri işlemiş olursunuz.

### Log Yönetimi İçin Tavsiyeler

1. **Aydınlatma**: Kullanıcılara, sorgularının log'landığı, hangi amaçla, ne kadar süreyle saklandığı açıklanmalı.
2. **Saklama süresi sınırlı tut**: Operasyonel ihtiyaçlar (hata ayıklama, kalite iyileştirme) için tipik 30-90 gün yeterlidir.
3. **PII redaction at-source**: Log'lara yazılmadan önce isim, TC, telefon, adres gibi yapısal PII'lar regex/NER ile maskelenir.
4. **Log erişimini sınırla**: Log'lara sadece operasyon ve güvenlik ekibinin yetkili üyeleri erişebilmeli, audit edilmeli.
5. **Log'ları eğitim için kullanma**: Üretim kullanıcı log'larını model fine-tuning için kullanmak, çok güçlü bir hukuki sebep olmadan yapılmamalı. Bunun için ayrı ve açık rıza tercih edilir.

## Çıktıdaki Kişisel Veri (Halüsinasyon Riski)

LLM, eğitim verisinden hatırladığı veya tahmin ettiği kişisel verileri çıktıda üretebilir. Bu, KVKK kapsamında **doğruluk ilkesi**ne (Madde 4/2-d) aykırılık doğurabilir — özellikle bilgi yanlışsa.

### Tedbirler

- **Output filtering**: Çıktı, kullanıcıya gösterilmeden önce isim, TC, telefon gibi yapısal PII için tarama yapılır.
- **Grounding zorunluluğu**: RAG senaryolarında, model yalnızca getirilen bağlamdan cevap üretmeli (sıkı prompt engineering ile). "Bağlamda yoksa, bilmiyorum de" yönergesi.
- **Doğruluk uyarısı**: Kullanıcı arayüzünde, AI çıktılarının her zaman doğrulanmasının önerildiği belirtilir.

## Otomatik Karar Verme

KVKK Madde 11, ilgili kişiye **otomatik sistemlerce yapılan analizlere itiraz hakkı** tanır. Bu, AI sistemleri için kritiktir.

### Hangi Kararlar Bu Kapsama Girer?

- Kredi başvurusunun otomatik reddi
- İşe alım sürecinde otomatik CV elemesi
- Sigorta priminin AI tarafından belirlenmesi
- Müşteriye otomatik fiyatlandırma (dinamik fiyat)
- Suistimal tespiti modellerinin "müşteri risk" etiketlemesi

### Yükümlülükler

1. **Şeffaflık**: Karar verme sürecinin AI içerdiği açıklanır.
2. **Anlamlı bilgi**: Sürecin "mantığı" hakkında ilgili kişiye anlamlı bilgi verilir.
3. **İnsan müdahalesi hakkı**: Karara itiraz halinde, gerçek bir insanın yeniden inceleme yapması sağlanır.
4. **Sonuçların açıklanması**: Sistemin olası sonuçları (neye yol açacağı) açıklanır.

## KVKK Uyumlu LLM Mimarisi: Pratik Bir Şablon

```
[Kullanıcı] 
   ↓ (Aydınlatılmış sorgu)
[Input Filter: PII Redaction]
   ↓
[RAG Retrieval (Vector Store)]
   ↓ (Sadece yetkilendirilmiş içerik)
[LLM Inference]
   ↓
[Output Filter: PII Redaction + Hallucination Check]
   ↓
[Response]
   ↓
[Audit Log: Maskelenmiş prompt + response, kullanıcı kimliği, zaman]
```

Mimaride dikkat edilecek noktalar:

- Input filter, kullanıcı kasıtlı olarak PII girmiş olsa bile (örneğin "Ahmet Yılmaz hakkında bilgi") log'a maskelenmiş hali gider.
- Vector store, kullanıcı yetkisine göre filtrelenir (RBAC).
- Output filter, modelin halüsinasyonla ürettiği isim/numara çıktıları için ek koruma sağlar.
- Audit log, KVK Kurumu denetimi durumunda kanıt olarak kullanılır.

## KVK Kurumu'nun Mevcut Tutumu (2024-2026)

Kurum'un kararlarından çıkan eğilimler:

- **AI sistemlerinin "kara kutu" gerekçesi kabul edilmiyor**: Karar nasıl üretildiyse açıklayıcı bilgi sunulması bekleniyor.
- **Yurt dışı LLM API kullanımı dikkat istiyor**: OpenAI, Anthropic, Google API'ları kullanılırken yurt dışına aktarım yükümlülükleri (Madde 9) tam olarak karşılanmalı. Tipik çözüm: kurumsal anlaşma + DPA + yeterli koruma değerlendirmesi.
- **Çocuk verilerinde AI sıfır tolerans**: Çocukların kişisel verileriyle eğitilmiş veya çocuklara yönelik AI sistemleri çok sıkı denetlenmektedir.
- **Sentetik veri argümanı her zaman geçerli değil**: Eğer sentetik veri orijinal veri seti üzerinden ileri yöntemlerle ters mühendislikle çözülebiliyorsa, kişisel veri sayılma riski sürer.

## Hızlı Kontrol Listesi

Yeni bir AI projesi başlatırken aşağıdaki soruları yanıtlayın:

- [ ] Bu proje hangi kişisel verileri işleyecek? (Veri envanteri)
- [ ] İşleme için hukuki sebep ne? (Aydınlatma metni hazırlandı mı?)
- [ ] Eğitim verisinde özel nitelikli veri var mı?
- [ ] Vector store'da silme/güncelleme operasyonel olarak çalışıyor mu?
- [ ] Prompt log'ları PII açısından maskelenecek mi? Saklama süresi belirlendi mi?
- [ ] Otomatik karar verme var mı? İnsan müdahalesi mekanizması hazır mı?
- [ ] Yurt dışı API kullanılacaksa, KVKK Madde 9 nasıl karşılanıyor?
- [ ] DPIA (KVKK eşdeğeri: VRD - Veri Koruma Etki Değerlendirmesi) tamamlandı mı?
- [ ] İlgili kişi haklarına yanıt verme süreci var mı? (silme, düzeltme, itiraz)
- [ ] Olay (sızıntı) durumunda 72 saat içinde bildirim sistemi hazır mı?
