# Kişisel Yapay Zeka Stilisti

Türkçe kıyafet veri seti üzerinde semantik arama yapan, Gemini AI destekli moda öneri chatbotu. Kullanıcı doğal dilde soru sorar ("Okula ne giysem?"), sistem hem stil önerisi üretir hem de gerçek ürün veri setinden en yakın eşleşmeleri getirir.

---

## Mimari

```
Kullanıcı sorusu
       │
       ▼
 Gemini 2.5 Flash  ──►  Stil önerisi + [ARA: ...] etiketleri
                                           │
                                           ▼
                              FAISS Semantik Arama
                         (paraphrase-multilingual-MiniLM-L12-v2)
                                           │
                                           ▼
                              Gerçek ürün verisi (cleaned_clothes.csv)
```

## Teknolojiler

| Katman | Teknoloji |
|---|---|
| Arayüz | Streamlit |
| LLM | Google Gemini 2.5 Flash |
| Embedding | `paraphrase-multilingual-MiniLM-L12-v2` (Sentence Transformers) |
| Vektör Arama | FAISS (IndexFlatL2) |
| Veri | Pazarium.com.tr'den Playwright ile çekilmiş ~50K Türkçe kıyafet verisi |

---

## Proje Yapısı

```
├── src/
│   ├── app.py              # Streamlit arayüzü
│   ├── smart_recommender.py # Gemini + FAISS öneri motoru
│   ├── embedder.py         # FAISS indeks oluşturucu
│   ├── data_cleaner.py     # NLP ön işleme (Türkçe stopword temizliği)
│   └── scraper.py          # Playwright tabanlı veri çekici
├── data/
│   ├── clothes.csv         # Ham veri
│   └── cleaned_clothes.csv # Temizlenmiş veri
├── models.nosync/          # FAISS indeksi (git'e dahil değil)
├── .env                    # API key (git'e dahil değil)
└── requirements.txt
```

---

## Kurulum

```bash
# 1. Repoyu klonla
git clone https://github.com/KULLANICI_ADIN/kombin-web.git
cd kombin-web

# 2. Sanal ortam oluştur
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Bağımlılıkları yükle
pip install -r requirements.txt

# 4. API key'i ayarla
echo "GEMINI_API_KEY=senin_key_buraya" > .env
```

## Çalıştırma

**İlk kez çalıştırıyorsan** FAISS indeksini oluşturman gerekir:

```bash
python src/data_cleaner.py   # Veriyi temizle
python src/embedder.py       # FAISS indeksini oluştur
```

Ardından uygulamayı başlat:

```bash
streamlit run src/app.py
```

---

## Nasıl Çalışır?

1. **Veri toplama:** `scraper.py`, Playwright ile Pazarium'dan Türkçe kıyafet isimleri çeker.
2. **Ön işleme:** `data_cleaner.py`, NLTK Türkçe stopword listesiyle metinleri temizler.
3. **Vektörleme:** `embedder.py`, çok dilli MiniLM modeliyle her ürünü 384 boyutlu vektöre dönüştürür ve FAISS indeksine kaydeder.
4. **Öneri:** Kullanıcı sorusu Gemini'ye gönderilir; Gemini `[ARA: ...]` etiketleriyle aranacak ürünleri işaretler. Bu etiketler FAISS'te aranarak gerçek veri setindeki en yakın ürünle değiştirilir.
