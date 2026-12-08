from datetime import date
from typing import Dict, Any

# 01.07.2026 - 31.12.2026 dönemi resmi kıdem tazminatı tavanı (TL)
VARSAYILAN_KIDEM_TAVANI_2026_H2 = 73729.87
DAMGA_VERGISI_ORANI = 0.00759  # Binde 7,59


def hesapla_kidem_tazminati(
    ise_giris_tarihi: str,
    isten_cikis_tarihi: str,
    giydirilmis_brut_ucret: float,
    kidem_tavani: float = VARSAYILAN_KIDEM_TAVANI_2026_H2,
    damga_vergisi_orani: float = DAMGA_VERGISI_ORANI
) -> Dict[str, Any]:
    """
    1475 Sayılı İş Kanunu Madde 14'e göre kıdem tazminatı hak edişini,
    tavan kontrolünü, damga vergisi kesintisini ve net tazminatı hesaplar.

    Args:
        ise_giris_tarihi: 'YYYY-AA-GG' formatında işe giriş tarihi.
        isten_cikis_tarihi: 'YYYY-AA-GG' formatında işten çıkış tarihi.
        giydirilmis_brut_ucret: Aylık brüt maaş + düzenli para/parayla ölçülebilir yan haklar (TL).
        kidem_tavani: İlgili dönem kıdem tazminatı tavanı (Varsayılan: 2026 2. yarı tavanı).
        damga_vergisi_orani: Damga vergisi oranı (Varsayılan: 0.00759).

    Returns:
        Hak ediş durumu, tavan kontrolü, brüt/net kıdem tazminatı ve yasal dayanak sözlüğü.
    """
    if giydirilmis_brut_ucret <= 0:
        raise ValueError("Giydirilmiş brüt ücret sıfırdan büyük olmalıdır.")

    giris = date.fromisoformat(ise_giris_tarihi)
    cikis = date.fromisoformat(isten_cikis_tarihi)

    if cikis < giris:
        raise ValueError("İşten çıkış tarihi işe giriş tarihinden önce olamaz.")

    toplam_gun = (cikis - giris).days
    tam_yil = cikis.year - giris.year - (
        (cikis.month, cikis.day) < (giris.month, giris.day)
    )

    if tam_yil < 1:
        return {
            "kanun_maddesi": "1475 Sayılı İş Kanunu Madde 14",
            "hak_kazandi_mi": False,
            "calisilan_toplam_gun": toplam_gun,
            "brut_kidem_tazminati_tl": 0.0,
            "net_kidem_tazminati_tl": 0.0,
            "aciklama": "Kıdem tazminatına hak kazanmak için aynı işverene bağlı en az 1 tam yıl çalışmış olmak gerekir."
        }

    tavan_uygulandi_mi = giydirilmis_brut_ucret > kidem_tavani
    hesaba_esas_ucret = min(giydirilmis_brut_ucret, kidem_tavani)

    brut_kidem = round((toplam_gun / 365.0) * hesaba_esas_ucret, 2)
    damga_vergisi = round(brut_kidem * damga_vergisi_orani, 2)
    net_kidem = round(brut_kidem - damga_vergisi, 2)

    return {
        "kanun_maddesi": "1475 Sayılı İş Kanunu Madde 14",
        "hak_kazandi_mi": True,
        "calisilan_toplam_gun": toplam_gun,
        "tamamlanan_yil": tam_yil,
        "giydirilmis_brut_ucret_tl": giydirilmis_brut_ucret,
        "uygulanan_donem_tavani_tl": kidem_tavani,
        "tavan_uygulandi_mi": tavan_uygulandi_mi,
        "hesaba_esas_ucret_tl": hesaba_esas_ucret,
        "brut_kidem_tazminati_tl": brut_kidem,
        "damga_vergisi_kesintisi_tl": damga_vergisi,
        "net_kidem_tazminati_tl": net_kidem,
        "not": "Yasal tavan dahilindeki kıdem tazminatından gelir vergisi ve SGK primi kesilmez, yalnızca damga vergisi kesilir."
    }
