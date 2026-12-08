from datetime import date
from typing import Dict, Any, Optional


def hesapla_ihbar_suresi(
    ise_giris_tarihi: str,
    fesih_bildirim_tarihi: str,
    aylik_brut_ucret: Optional[float] = None
) -> Dict[str, Any]:
    """
    4857 Sayılı İş Kanunu Madde 17'ye göre kıdem süresine bağlı ihbar süresini
    ve istenirse brüt ihbar tazminatı tutarını hesaplar.

    Args:
        ise_giris_tarihi: 'YYYY-AA-GG' formatında işe giriş tarihi.
        fesih_bildirim_tarihi: 'YYYY-AA-GG' formatında fesih bildirimi tarihi.
        aylik_brut_ucret: İhbar tazminatı hesaplanacaksa aylık brüt maaş (TL).

    Returns:
        İhbar haftası, günü, yasal dayanak ve varsa brüt tazminat tutarını içeren sözlük.
    """
    giris = date.fromisoformat(ise_giris_tarihi)
    fesih = date.fromisoformat(fesih_bildirim_tarihi)

    if fesih < giris:
        raise ValueError("Fesih tarihi işe giriş tarihinden önce olamaz.")

    calisilan_gun = (fesih - giris).days
    calisilan_ay = calisilan_gun / 30.4375

    if calisilan_ay < 6:
        ihbar_hafta = 2
        kidem_dilimi = "6 aydan az"
    elif calisilan_ay < 18:
        ihbar_hafta = 4
        kidem_dilimi = "6 ay - 1,5 yıl arası"
    elif calisilan_ay < 36:
        ihbar_hafta = 6
        kidem_dilimi = "1,5 yıl - 3 yıl arası"
    else:
        ihbar_hafta = 8
        kidem_dilimi = "3 yıldan fazla"

    ihbar_gun = ihbar_hafta * 7

    sonuc: Dict[str, Any] = {
        "kanun_maddesi": "4857 Sayılı İş Kanunu Madde 17",
        "calisilan_toplam_gun": calisilan_gun,
        "kidem_dilimi": kidem_dilimi,
        "ihbar_suresi_hafta": ihbar_hafta,
        "ihbar_suresi_gun": ihbar_gun,
        "gunluk_is_arama_izni_saat": 2,
    }

    if aylik_brut_ucret is not None and aylik_brut_ucret > 0:
        gunluk_brut = aylik_brut_ucret / 30.0
        brut_ihbar_tazminati = round(gunluk_brut * ihbar_gun, 2)
        sonuc["brut_ihbar_tazminati_tl"] = brut_ihbar_tazminati

    return sonuc
