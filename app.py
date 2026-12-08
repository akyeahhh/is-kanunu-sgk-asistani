import streamlit as st
from typing import Any
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.callbacks import BaseCallbackHandler
from bot_agent import agent_executor

ARAC_ETIKETLERI = {
    "mevzuat_ara": "📚 Mevzuat Bilgi Tabanı Taranıyor (RAG)",
    "arac_ihbar_hesapla": "🧮 İhbar Süresi & Tazminatı Hesaplanıyor (4857/Md. 17)",
    "arac_yillik_izin_hesapla": "📅 Yıllık İzin Hakkı Hesaplanıyor (4857/Md. 53)",
    "arac_fazla_mesai_hesapla": "⏱️ Fazla Mesai Ücreti Hesaplanıyor (4857/Md. 41)",
    "arac_kidem_hesapla": "💼 Kıdem Tazminatı & Tavan Kontrolü Yapılıyor (1475/Md. 14)",
}


class StreamlitToolCallback(BaseCallbackHandler):
    """Ajanın araç çağrılarını yakalayıp st.status içine canlı yazar."""

    def __init__(self, status_container):
        self.status = status_container
        self.kullanilan_araclar = []

    def on_tool_start(
        self, serialized: dict[str, Any], input_str: str, **kwargs: Any
    ) -> None:
        arac_adi = serialized.get("name", "bilinmeyen_arac")
        etiket = ARAC_ETIKETLERI.get(arac_adi, f"⚙️ {arac_adi}")
        self.kullanilan_araclar.append(etiket)

        self.status.update(label=etiket, state="running")
        self.status.markdown(f"**{etiket}**")
        self.status.caption(f"Girdi: `{input_str}`")

    def on_tool_end(self, output: Any, **kwargs: Any) -> None:
        self.status.markdown("✅ *Araç sonucu alındı.*")
        self.status.divider()

    def on_tool_error(self, error: BaseException, **kwargs: Any) -> None:
        self.status.error(f"Araç hatası: {error}")


st.set_page_config(
    page_title="4857 & SGK Mevzuat Asistanı",
    page_icon="⚖️",
    layout="centered",
)

st.title("⚖️ 4857 İş Kanunu & SGK Asistanı")
st.caption("Temel mevzuat sorguları (RAG) ve yasal hesaplamalar (İhbar, Kıdem, İzin, Fazla Mesai)")

if "messages" not in st.session_state:
    st.session_state.messages = [
        AIMessage(
            content=(
                "Merhaba! 4857 Sayılı İş Kanunu ve SGK temel kuralları hakkında soru sorabilir; "
                "ihbar süresi, yıllık izin, fazla mesai veya kıdem tazminatı hesaplatabilirsiniz."
            )
        )
    ]

with st.sidebar:
    st.header("Ayarlar & Hızlı Test")
    if st.button("🗑️ Sohbeti Temizle", use_container_width=True):
        st.session_state.messages = [st.session_state.messages[0]]
        st.rerun()

    st.divider()
    st.markdown("**Örnek Sorular:**")
    st.markdown(
        "- *Deneme süresi en fazla kaç aydır?*\n"
        "- *15.01.2023 girişli, 08.12.2026 çıkışlı, 80.000 TL giydirilmiş brüt maaşlı çalışanın kıdem tazminatı ne kadar?*\n"
        "- *Haftalık 40 saatlik sözleşmeyle 48 saat çalışan (brüt 45.000 TL) ne kadar fazla mesai alır?*"
    )

for msg in st.session_state.messages:
    role = "user" if isinstance(msg, HumanMessage) else "assistant"
    with st.chat_message(role):
        st.markdown(msg.content)

if prompt := st.chat_input("Mevzuat sorunuzu veya hesaplama talebinizi yazın..."):
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.status("Düşünülüyor...", expanded=True) as status:
            callback = StreamlitToolCallback(status)
            try:
                response = agent_executor.invoke(
                    {
                        "input": prompt,
                        "chat_history": st.session_state.messages,
                    },
                    config={"callbacks": [callback]},
                )
                cevap = response["output"]

                arac_sayisi = len(callback.kullanilan_araclar)
                baslik = (
                    f"Tamamlandı ({arac_sayisi} araç kullanıldı)"
                    if arac_sayisi > 0
                    else "Doğrudan yanıtlandı"
                )
                status.update(label=baslik, state="complete", expanded=False)

            except Exception as e:
                status.update(label="Hata oluştu", state="error", expanded=True)
                st.error(f"Bir hata oluştu: {e}")
                st.stop()

        st.markdown(cevap)
        st.session_state.messages.append(HumanMessage(content=prompt))
        st.session_state.messages.append(AIMessage(content=cevap))
