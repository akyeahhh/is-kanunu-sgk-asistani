from typing import Dict, Any


def hesapla_fazla_mesai(
    aylik_brut_ucret: float,
    haftalik_sozlesme_saati: float,
    fiili_calisilan_saat: float
) -> Dict[str, Any]:
    """
    4857 Sayılı İş Kanunu Madde 41'e göre 'Fazla Sürelerle Çalışma' (%25 zamlı)
    ve 'Fazla Çalışma' (%50 zamlı) saatleri ile toplam brüt ücreti hesaplar.

    Args:
        aylik_brut_ucret: İşçinin aylık brüt maaşı (TL).
        haftalik_sozlesme_saati: Sözleşmede belirlenen haftalık çalışma saati (maks. 45).
        fiili_calisilan_saat: İlgili haftada fiilen çalışılan toplam saat.

    Returns:
        Normal saatlik ücret, fazla sürelerle çalışma ve fazla mesai dökümü.
    """
    if aylik_brut_ucret <= 0:
        raise ValueError("Aylık brüt ücret sıfırdan büyük olmalıdır.")
    if haftalik_sozlesme_saati <= 0 or haftalik_sozlesme_saati > 45:
        raise ValueError("Haftalık yasal sözleşme süresi 1 ile 45 saat arasında olmalıdır.")

    saatlik_brut_ucret = aylik_brut_ucret / 225.0

    fazla_surelerle_saat = 0.0
    fazla_calisma_saat = 0.0

    if fiili_calisilan_saat > haftalik_sozlesme_saati:
        if fiili_calisilan_saat <= 45.0:
            fazla_surelerle_saat = fiili_calisilan_saat - haftalik_sozlesme_saati
        else:
            fazla_surelerle_saat = max(0.0, 45.0 - haftalik_sozlesme_saati)
            fazla_calisma_saat = fiili_calisilan_saat - 45.0

    fazla_surelerle_ucret = round(fazla_surelerle_saat * saatlik_brut_ucret * 1.25, 2)
    fazla_calisma_ucret = round(fazla_calisma_saat * saatlik_brut_ucret * 1.50, 2)
    toplam_brut_ek_ucret = round(fazla_surelerle_ucret + fazla_calisma_ucret, 2)

    serbest_zaman_dakika = round(
        (fazla_surelerle_saat * 75) + (fazla_calisma_saat * 90)
    )

    return {
        "kanun_maddesi": "4857 Sayılı İş Kanunu Madde 41",
        "saatlik_normal_brut_ucret_tl": round(saatlik_brut_ucret, 2),
        "fazla_surelerle_calisma_saat": fazla_surelerle_saat,
        "fazla_surelerle_calisma_ucreti_tl": fazla_surelerle_ucret,
        "fazla_calisma_saat": fazla_calisma_saat,
        "fazla_calisma_ucreti_tl": fazla_calisma_ucret,
        "toplam_brut_fazla_mesai_ucreti_tl": toplam_brut_ek_ucret,
        "alternatif_serbest_zaman_dakika": serbest_zaman_dakika,
        "yillik_yasal_ust_sinir_saat": 270
    }
