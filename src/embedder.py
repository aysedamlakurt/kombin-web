import pandas as pd
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import os

print("🚀 Vektörleme işlemi başlıyor...")
df = pd.read_csv('data/cleaned_clothes.csv')
df['cleaned_text'] = df['cleaned_text'].fillna('')
sentences = df['cleaned_text'].tolist()

# Çok dilli model (Türkçe verilerin için bu daha iyi sonuç verir)
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

all_embeddings = model.encode(sentences, show_progress_bar=True)

# FAISS indeksi oluştur
embeddings_array = np.array(all_embeddings).astype('float32')
index = faiss.IndexFlatL2(embeddings_array.shape[1])
index.add(embeddings_array)

os.makedirs('models.nosync', exist_ok=True)
faiss.write_index(index, 'models.nosync/clothes_index.faiss')

print("🎉 FAISS beyni 'models.nosync/clothes_index.faiss' olarak hazır!")