import pandas as pd
from sentence_transformers import SentenceTransformer
import faiss
import google.generativeai as genai
import os
import re
from dotenv import load_dotenv

load_dotenv()

# --- YAPAY ZEKA KURULUMU ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY, transport='rest')
llm_model = genai.GenerativeModel('gemini-2.5-flash')

# --- VERİ VE MODEL YÜKLEME ---
df = pd.read_csv('data/cleaned_clothes.csv')
# Türkçe veride en iyi sonuç veren model
embedder = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
index = faiss.read_index('models.nosync/clothes_index.faiss')

def find_best_match(query):
    """FAISS kullanarak Türkçe veri setinde en uygun ürünü bulur."""
    query_vector = embedder.encode([query.strip()]).astype('float32')
    distances, indices = index.search(query_vector, 1)
    idx = indices[0][0]
    return df.iloc[idx]['cleaned_text'] 

def kombin_yap(kullanici_istegi, gecmis=None):
    sistem_talimat = """Sen enerjik ve havalı bir moda danışmanısın.
Kullanıcıya tatlı bir giriş yap. Ardından birbirine yakışan EN AZ 2, EN FAZLA 3 parça öner.
Parçalar alt-üst olmak zorunda değil; elbise-ceket veya sadece takım da olabilir.

Her parça için şu formatı kullan:
- **[Parça Adı]** — [kısa stil notu]
  [ARA: arama tarifi]

[ARA: ...] etiketine SADECE ürünün fiziksel özelliklerini yaz: renk + kumaş/malzeme + kesim + kategori.
Marka adı, tasarımcı adı veya havalı isim YAZMA. Maksimum 5 kelime, Türkçe.
Doğru örnek: [ARA: siyah oversize uzun kollu ceket]
Yanlış örnek: [ARA: Oversize Blazer] veya [ARA: cool street style ceket]"""

    # Streamlit mesaj geçmişini Gemini formatına çevir (son mesaj hariç)
    gemini_gecmis = []
    if gecmis:
        for m in gecmis:
            rol = "model" if m["role"] == "assistant" else "user"
            gemini_gecmis.append({"role": rol, "parts": [{"text": m["content"]}]})

    try:
        chat = llm_model.start_chat(history=gemini_gecmis)
        response = chat.send_message(f"{sistem_talimat}\n\nKullanıcının isteği: '{kullanici_istegi}'")
        ai_metni = response.text

        aranacaklar = re.findall(r'\[ARA:(.*?)\]', ai_metni)
        final_metin = ai_metni

        for tarif in aranacaklar:
            if len(tarif.strip()) > 2:
                gercek_urun = find_best_match(tarif)
                final_metin = final_metin.replace(
                    f"[ARA:{tarif}]",
                    f"*Veri setinden en yakın ürün:* **{gercek_urun}**"
                )

        return final_metin
    except Exception as e:
        return f"Tatlım bir hata oldu: {str(e)}"