import pandas as pd
import re
import nltk
from nltk.corpus import stopwords
import ssl

try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

# Stopwords indir
nltk.download('stopwords')
# Senin verilerin Türkçe olduğu için Türkçe stopwords kullanıyoruz
stop_words = set(stopwords.words('turkish'))

def clean_text(text):
    if pd.isna(text):
        return ""
    text = str(text).lower()
    text = re.sub(r'[^\w\s]', '', text)
    words = text.split()
    cleaned_words = [w for w in words if w not in stop_words]
    return " ".join(cleaned_words)

print("🚀 Veri okuma başlıyor...")
# Dosya adını senin gönderdiğin gibi 'clothes.csv' olarak bıraktım
df = pd.read_csv('data/clothes.csv') 

# Senin sütun ismin 'text' olduğu için onu kullanıyoruz
df['cleaned_text'] = df['text'].apply(clean_text)

# Sadece gerekli sütunları sakla
final_df = df[['text', 'cleaned_text']]
final_df.to_csv('data/cleaned_clothes.csv', index=False)

print("🎉 Veri pırıl pırıl oldu ve 'data/cleaned_clothes.csv' olarak kaydedildi.")