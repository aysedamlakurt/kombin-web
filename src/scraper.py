from playwright.sync_api import sync_playwright
import pandas as pd
import time
import os

def pazarium_final_avci():
    os.makedirs('data', exist_ok=True)
    tum_urunler = []
    
    # Hedef linkimiz: Giyim kategorisi (Hem kadın hem erkek karışık, tam NLP'lik!)
    base_url = "https://www.pazarium.com.tr/tesettur-giyim"

    with sync_playwright() as p:
        # İzlemek istersen headless=False yap, ama çok hızlı çeksin dersen True yapabilirsin
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        print("🚀 Operasyon: Pazarium Büyük Veri Avı Başladı!")
        
        # 50K için sayfa sayısını 500'e kadar zorlayabiliriz
        for pg in range(1, 1300): 
            target_url = f"{base_url}?ps={pg}"
            print(f"📡 Sayfa {pg} yükleniyor...")
            
            try:
                # Site çok hafif olduğu için 30 saniye hayli hayli yeter
                page.goto(target_url, wait_until="domcontentloaded", timeout=30000)
                
                # Sayfanın yüklenmesi için minik bir es
                time.sleep(1.5)
                
                # Pazarium'un ürün isimlerini yakalayan nokta atışı seçiciler
                # 'showcase-title' ve 'product-name' genelde en garantisidir
                isim_elementleri = page.locator('.showcase-title, .product-name, .product-title').all_inner_texts()
                
                if not isim_elementleri:
                    print("🛑 Sayfada ürün bulunamadı, reyon bitti sanırım.")
                    break
                
                for isim in isim_elementleri:
                    isim_temiz = isim.strip()
                    if len(isim_temiz) > 5:
                        # NLP için veriyi zenginleştiriyoruz
                        tum_urunler.append({
                            "text": isim_temiz,
                            "source": "Pazarium",
                            "label": "Giyim"
                        })
                
                # HER SAYFADA KAYDET (M2 Air'in şarjı biterse emekler gitmesin!)
                df = pd.DataFrame(tum_urunler).drop_duplicates(subset=['text'])
                df.to_csv('data/pazarium_50k_dataset.csv', index=False)
                
                print(f"✅ Sayfa {pg} temiz! Toplam Benzersiz Veri: {len(df)}")

                # Hedefe ulaştıysak sistemi kapat
                if len(df) >= 50000:
                    print(f"🏆 ZAFER! {len(df)} ürünle 50K barajını yıktık!")
                    break

            except Exception as e:
                print(f"⚠️ Sayfa {pg} atlandı: {e}")
                continue

        browser.close()

if __name__ == "__main__":
    pazarium_final_avci()