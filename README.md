# ⚖️ 4857 Sayılı İş Kanunu & SGK Mevzuat Asistanı

**Hibrit RAG (Retrieval-Augmented Generation) + Deterministik Tool Calling** mimarisiyle geliştirilmiş, İnsan Kaynakları ve temel iş hukuku süreçleri için yapay zeka destekli mevzuat ve hesaplama asistanı.

🔗 **Canlı Demo:** [Uygulamayı Dene](https://is-kanunu-me.streamlit.app)

---

## 🎯 Çözülen Problem

Standart sohbet botları (LLM) iş hukuku ve bordro sorularında iki kritik hata yapar:
1. **Mevzuat Halüsinasyonu:** Güncel olmayan veya uydurma kanun maddeleri üretebilir.
2. **Matematiksel Hata:** Kıdem tazminatı tavanı, damga vergisi kesintisi veya 45 saat altı fazla sürelerle çalışma (%25 vs %50) gibi kademeli hesaplamalarda tutarsız sonuçlar verebilir.

Bu proje, **kavramsal bilgiyi doğrulanmış Markdown bilgi tabanından (RAG)**, **tüm sayısal hesaplamaları ise test edilmiş Python kütüphanesinden (`is_kanunu_lib`)** çekerek bu iki sorunu ortadan kaldırır.

---

## ✨ Özellikler

* **Kaynak Odaklı Mevzuat Arama (RAG):** 4857 Sayılı İş Kanunu ve 5510 Sayılı SGK temel kuralları `H2` başlıklarına ve YAML üst verilerine göre bölünerek **ChromaDB**'de indekslenir. Her yanıt dayanak kanun maddesiyle sunulur.
* **Deterministik Hesaplama Kütüphanesi (`is_kanunu_lib`):**
  * **İhbar Süresi & Tazminatı** (4857 / Madde 17 & Madde 27)
  * **Yıllık Ücretli İzin Hakkı** (4857 / Madde 53 — 18 yaş altı / 50 yaş üstü ve yer altı işçisi istisnaları dahil)
  * **Fazla Mesai & Fazla Sürelerle Çalışma** (4857 / Madde 41 — %25 / %50 ayrımı ve serbest zaman alternatifi)
  * **Kıdem Tazminatı** (1475 / Madde 14 — dönemsel tavan kontrolü ve damga vergisi kesintisi)
* **Şeffaf Ajan Arayüzü:** Streamlit `st.status` entegrasyonu ile ajanın arka planda hangi aracı çağırdığı kullanıcıya canlı olarak gösterilir.

---

## 🛠️ Teknoloji Yığını

* **LLM:** Google Gemini API (`gemini-2.5-flash`)
* **Orkestrasyon:** LangChain (Tool Calling Agent)
* **Vektör Veritabanı & Embedding:** ChromaDB + `intfloat/multilingual-e5-small` (HuggingFace)
* **Arayüz:** Streamlit

---

## 📁 Proje Yapısı

```text
├── app.py                  # Streamlit sohbet arayüzü ve canlı araç takibi
├── bot_agent.py            # LangChain ajan, RAG ve Tool Calling entegrasyonu
├── ingest.py               # Markdown bilgi tabanı parçalama ve ChromaDB indeksleme
├── requirements.txt        # Proje bağımlılıkları
├── is_kanunu_lib/          # Modüler yasal hesaplama kütüphanesi
│   ├── ihbar.py
│   ├── izin.py
│   ├── fazla_mesai.py
│   └── kidem.py
└── knowledge_base/         # YAML metadata destekli mevzuat Markdown dosyaları
```

---

## 🚀 Yerelde Çalıştırma

```bash
# 1. Depoyu klonlayın
git clone https://github.com/KULLANICI_ADINIZ/is-kanunu-sgk-asistani.git
cd is-kanunu-sgk-asistani

# 2. Bağımlılıkları kurun
pip install -r requirements.txt

# 3. Bilgi tabanını indeksleyin
python ingest.py

# 4. API anahtarını tanımlayıp uygulamayı başlatın
export GOOGLE_API_KEY="gemini_api_anahtariniz"
streamlit run app.py
```

---

## ⚠️ Yasal Uyarı
Bu proje eğitim ve portfolyo amaçlı geliştirilmiştir. Üretilen yanıtlar ve hesaplamalar bilgilendirme niteliğindedir; resmi hukuki veya mali müşavirlik tavsiyesi yerine geçmez.
