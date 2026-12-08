import time
from typing import Optional, Any
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from is_kanunu_lib import (
    hesapla_ihbar_suresi,
    hesapla_yillik_izin,
    hesapla_fazla_mesai,
    hesapla_kidem_tazminati,
)

# 1. Ücretsiz Yerel Embedding ve ChromaDB Bağlantısı
embeddings = HuggingFaceEmbeddings(model_name="intfloat/multilingual-e5-small")
vectorstore = Chroma(
    persist_directory="./chroma_mevzuat_db",
    embedding_function=embeddings
)
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})


# 2. Araçlar (RAG + Python Kütüphanesi)
@tool
def mevzuat_ara(sorgu: str) -> str:
    """4857 Sayılı İş Kanunu ve SGK temel kurallarını içeren bilgi tabanında arama yapar."""
    dokumanlar = retriever.invoke(sorgu)
    if not dokumanlar:
        return "Bilgi tabanında ilgili kayıt bulunamadı."
    return "\n\n---\n\n".join(
        f"[{doc.metadata.get('kanun', 'Kaynak')} - {doc.metadata.get('konu', '')}]\n{doc.page_content}"
        for doc in dokumanlar
    )


@tool
def arac_ihbar_hesapla(
    ise_giris_tarihi: str,
    fesih_bildirim_tarihi: str,
    aylik_brut_ucret: Optional[float] = None
) -> dict:
    """4857 Madde 17'ye göre ihbar süresini ve brüt tazminatı hesaplar. Tarihler 'YYYY-AA-GG' olmalıdır."""
    return hesapla_ihbar_suresi(ise_giris_tarihi, fesih_bildirim_tarihi, aylik_brut_ucret)


@tool
def arac_yillik_izin_hesapla(
    ise_giris_tarihi: str,
    hesaplama_tarihi: str,
    dogum_tarihi: str,
    yer_alti_isci_mi: bool = False
) -> dict:
    """4857 Madde 53'e göre yıllık ücretli izin hakkını hesaplar. Tarihler 'YYYY-AA-GG' olmalıdır."""
    return hesapla_yillik_izin(ise_giris_tarihi, hesaplama_tarihi, dogum_tarihi, yer_alti_isci_mi)


@tool
def arac_fazla_mesai_hesapla(
    aylik_brut_ucret: float,
    haftalik_sozlesme_saati: float,
    fiili_calisilan_saat: float
) -> dict:
    """4857 Madde 41'e göre fazla sürelerle çalışma (%25) ve fazla çalışma (%50) ücretini hesaplar."""
    return hesapla_fazla_mesai(aylik_brut_ucret, haftalik_sozlesme_saati, fiili_calisilan_saat)


@tool
def arac_kidem_hesapla(
    ise_giris_tarihi: str,
    isten_cikis_tarihi: str,
    giydirilmis_brut_ucret: float
) -> dict:
    """1475 Madde 14'e göre kıdem tazminatını, tavan kontrolünü ve net tutarı hesaplar. Tarihler 'YYYY-AA-GG' olmalıdır."""
    return hesapla_kidem_tazminati(ise_giris_tarihi, isten_cikis_tarihi, giydirilmis_brut_ucret)


# 3. Araç Listesi ve Ücretsiz Gemini API (Retry + Fallback)
araclar = [
    mevzuat_ara,
    arac_ihbar_hesapla,
    arac_yillik_izin_hesapla,
    arac_fazla_mesai_hesapla,
    arac_kidem_hesapla,
]

birincil_llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0,
    max_retries=2,
)
yedek_llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    temperature=0,
    max_retries=2,
)

SYSTEM_PROMPT = """Sen, 4857 Sayılı İş Kanunu ve 5510 Sayılı SGK Mevzuatı konusunda temel operasyonel destek veren bir İK ve Mevzuat Asistanısın.
1. Kavramsal sorular için mutlaka `mevzuat_ara` aracını kullan.
2. İhbar, izin, fazla mesai ve kıdem hesaplamalarını asla zihinden yapma; ilgili Python aracını çağır.
3. Hesaplama için zorunlu bir veri eksikse tahmin yürütme, kullanıcıdan iste.
4. Yanıtlarında mutlaka dayanak kanun ve madde numarasını belirt.
5. Bilgi tabanında olmayan konularda tahmin yürütme; kapsam dışı olduğunu belirt.
6. Her yanıtın sonuna "Not: Bilgilendirme amaçlıdır, resmi hukuki tavsiye niteliği taşımaz." ekle."""


class MevzuatAgent:
    """LangChain sürüm değişikliklerinden etkilenmeyen, yoğunluk toleranslı ajan."""

    def __init__(self, primary_model, fallback_model, tools, system_prompt: str):
        self.primary_with_tools = primary_model.bind_tools(tools)
        self.fallback_with_tools = fallback_model.bind_tools(tools)
        self.tools_by_name = {t.name: t for t in tools}
        self.system_prompt = system_prompt

    def _model_cagir(self, messages, config):
        try:
            return self.primary_with_tools.invoke(messages, config=config)
        except Exception as e:
            if "503" in str(e) or "UNAVAILABLE" in str(e) or "429" in str(e):
                time.sleep(2)
                return self.fallback_with_tools.invoke(messages, config=config)
            raise

    def invoke(self, inputs: dict[str, Any], config: Optional[dict] = None) -> dict[str, str]:
        messages = [SystemMessage(content=self.system_prompt)]
        if inputs.get("chat_history"):
            history = list(inputs["chat_history"])
            while history and not isinstance(history[0], HumanMessage):
                history.pop(0)
            messages.extend(history)
        messages.append(HumanMessage(content=inputs["input"]))

        for _ in range(5):
            ai_msg = self._model_cagir(messages, config)
            messages.append(ai_msg)

            if not getattr(ai_msg, "tool_calls", None):
                content = ai_msg.content
                if isinstance(content, list):
                    text = "".join(
                        part.get("text", "") if isinstance(part, dict) else str(part)
                        for part in content
                    )
                else:
                    text = str(content)
                return {"output": text}

            for tc in ai_msg.tool_calls:
                secilen_arac = self.tools_by_name.get(tc["name"])
                if secilen_arac is None:
                    sonuc = f"Hata: '{tc['name']}' adlı araç bulunamadı."
                else:
                    sonuc = secilen_arac.invoke(tc["args"], config=config)
                messages.append(ToolMessage(content=str(sonuc), tool_call_id=tc["id"]))

        return {"output": "İşlem adım sınırına ulaştı, lütfen sorunuzu biraz daha netleştirerek tekrar deneyin."}


agent_executor = MevzuatAgent(birincil_llm, yedek_llm, araclar, SYSTEM_PROMPT)
