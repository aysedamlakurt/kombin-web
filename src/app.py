import streamlit as st
import os
import sys

# Modül yolu ayarı (Aynı klasördeki smart_recommender'ı bulması için)
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

# smart_recommender'dan fonksiyonu güvenli çekme
try:
    from smart_recommender import kombin_yap
except ImportError:
    st.error("Hata: 'smart_recommender.py' dosyası 'src' klasöründe bulunamadı!")

# Sayfa Ayarları
st.set_page_config(page_title="AI Moda Stilisti", page_icon="💅", layout="wide")

# Sohbet geçmişi ve login kontrolü
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- SIDEBAR ---
with st.sidebar:
    st.title("💖 Stilistim")
    st.write("Gardırobunla en uyumlu kombinleri bulalım.")
    st.divider()
    
    st.info("""
    **İpucu:**
    'Okula giderken ne giysem?' veya 'Siyah blazer ceketime uygun ne var?' gibi sorular sorabilirsin.
    """)
    
    if st.button("🗑️ Sohbeti Temizle"):
        st.session_state.messages = []
        st.rerun()

# --- ANA EKRAN ---
st.title("👗 Kişisel Yapay Zeka Stilistin")

# Mesajları Görüntüle (Chatbot görünümü için)
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

# Sohbet Girişi
user_query = st.chat_input("Bugün ne giymek istersin?")

if user_query:
    # 1. Kullanıcı mesajını göster ve kaydet
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    # 2. Öneri oluştur
    with st.chat_message("assistant"):
        with st.spinner("Dolabını karıştırıyorum... ✨"):
            try:
                # smart_recommender'dan önerileri al
                response = kombin_yap(user_query, st.session_state.messages)
                
                if response:
                    st.markdown(response)
                    # Geçmişe kaydet
                    st.session_state.messages.append({"role": "assistant", "content": response})
                else:
                    st.error("Maalesef şu an bir öneri oluşturamadım.")
                    
            except Exception as e:
                # Hata yönetimi
                error_msg = str(e)
                if "429" in error_msg:
                    st.error("🚨 Google API limiti doldu. Lütfen 30-60 saniye bekleyip tekrar dene.")
                elif "EmptyDataError" in error_msg:
                    st.error("📂 Veri dosyası (cleaned_clothes.csv) boş görünüyor. Lütfen önce data_cleaner.py çalıştır.")
                else:
                    st.error(f"❌ Bir teknik hata oluştu: {error_msg}")