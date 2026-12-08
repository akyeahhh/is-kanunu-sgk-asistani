from datetime import date
from typing import Dict, Any


def hesapla_yillik_izin(
    ise_giris_tarihi: str,
    hesaplama_tarihi: str,
    dogum_tarihi: str,
    yer_alti_isci_mi: bool = False
) -> Dict[str, Any]:
    """
    4857 Sayılı İş Kanunu Madde 53'e göre işçinin yıllık ücretli izin hakkını hesaplar.
    18 yaş altı / 50 yaş üstü koruma sınırını ve yer altı işçisi ek süresini dikkate alır.

    Args:
        ise_giris_tarihi: 'YYYY-AA-GG' formatında işe giriş tarihi.
        hesaplama_tarihi: 'YYYY-AA-GG' formatında izin hakkının sorgulandığı tarih.
        dogum_tarihi: 'YYYY-AA-GG' formatında işçinin doğum tarihi.
        yer_alti_isci_mi: Yer altı işlerinde çalışıyorsa True.

    Returns:
        Hak edilen izin günü, kıdem yılı ve uygulanan istisnaları içeren sözlük.
    """
    giris = date.fromisoformat(ise_giris_tarihi)
    bugun = date.fromisoformat(hesaplama_tarihi)
    dogum = date.fromisoformat(dogum_tarihi)

    if bugun < giris:
        raise ValueError("Hesaplama tarihi işe giriş tarihinden önce olamaz.")

    tam_yil = bugun.year - giris.year - (
        (bugun.month, bugun.day) < (giris.month, giris.day)
    )

    yas = bugun.year - dogum.year - (
        (bugun.month, bugun.day) < (dogum.month, dogum.day)
    )

    if tam_yil < 1:
        return {
            "kanun_maddesi": "4857 Sayılı İş Kanunu Madde 53",
            "tamamlanan_kidem_yili": tam_yil,
            "hak_edilen_izin_gunu": 0,
            "aciklama": "Yıllık ücretli izne hak kazanmak için deneme süresi dahil en az 1 tam yıl çalışmış olmak gerekir."
        }

    if 1 <= tam_yil <= 5:
        temel_izin = 14
    elif 5 < tam_yil < 15:
        temel_izin = 20
    else:
        temel_izin = 26

    uygulanan_istisnalar = []

    if (yas <= 18 or yas >= 50) and temel_izin < 20:
        temel_izin = 20
        uygulanan_istisnalar.append(f"Yaş istisnası ({yas} yaş) nedeniyle alt sınır 20 gün uygulandı.")

    if yer_alti_isci_mi:
        temel_izin += 4
        uygulanan_istisnalar.append("Yer altı işlerinde çalışma nedeniyle +4 gün eklendi.")

    return {
        "kanun_maddesi": "4857 Sayılı İş Kanunu Madde 53",
        "tamamlanan_kidem_yili": tam_yil,
        "isci_yasi": yas,
        "hak_edilen_izin_gunu": temel_izin,
        "istisnalar": uygulanan_istisnalar,
        "not": "İzin süresine rastlayan hafta tatili ve resmi tatil günleri izin süresinden sayılmaz."
    }
