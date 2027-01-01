#!/usr/bin/env python3
"""
Akal-Voice-ID — Indonesian & Islamic Text Normalizer
Mengubah teks mentah Indonesia (rupiah, angka, jam, tanggal, satuan teknis,
dan istilah/sitasi Islami) menjadi teks terucap yang natural untuk model TTS.
"""

import re

SATUAN = [
    "", "satu", "dua", "tiga", "empat", "lima",
    "enam", "tujuh", "delapan", "sembilan", "sepuluh", "sebelas",
]

BULAN_ID = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
    9: "September", 10: "Oktober", 11: "November", 12: "Desember",
}


def terbilang(n: int) -> str:
    """Konversi bilangan bulat non-negatif ke kata Bahasa Indonesia."""
    if n < 0:
        return "minus " + terbilang(-n)
    if n == 0:
        return "nol"
    if n < 12:
        return SATUAN[n]
    if n < 20:
        return terbilang(n - 10) + " belas"
    if n < 100:
        puluh, sisa = divmod(n, 10)
        return (SATUAN[puluh] + " puluh" + (" " + terbilang(sisa) if sisa else "")).strip()
    if n < 200:
        return ("seratus" + (" " + terbilang(n - 100) if n > 100 else "")).strip()
    if n < 1000:
        ratus, sisa = divmod(n, 100)
        return (SATUAN[ratus] + " ratus" + (" " + terbilang(sisa) if sisa else "")).strip()
    if n < 2000:
        return ("seribu" + (" " + terbilang(n - 1000) if n > 1000 else "")).strip()
    if n < 1_000_000:
        ribu, sisa = divmod(n, 1000)
        return (terbilang(ribu) + " ribu" + (" " + terbilang(sisa) if sisa else "")).strip()
    if n < 1_000_000_000:
        juta, sisa = divmod(n, 1_000_000)
        return (terbilang(juta) + " juta" + (" " + terbilang(sisa) if sisa else "")).strip()
    if n < 1_000_000_000_000:
        miliar, sisa = divmod(n, 1_000_000_000)
        return (terbilang(miliar) + " miliar" + (" " + terbilang(sisa) if sisa else "")).strip()
    triliun, sisa = divmod(n, 1_000_000_000_000)
    return (terbilang(triliun) + " triliun" + (" " + terbilang(sisa) if sisa else "")).strip()


def _digits_spell(s: str) -> str:
    return " ".join(terbilang(int(ch)) for ch in s if ch.isdigit())


# "AS" dan "RA" hanya gelar doa bila menempel pada nama nabi, malaikat, atau sahabat.
# Di luar itu "AS" berarti Amerika Serikat dan "RA" (mis. RA Kartini) dibiarkan.
_NAMA_LANJUTAN = r"(?:\s+(?:bin|binti|[A-Z][\w'-]*)){0,4}"
_AS_GELAR_RE = re.compile(
    r"\b((?:Nabi\s+[A-Z][\w'-]*|Malaikat\s+[A-Z][\w'-]*|Adam|Idris|Nuh|Hud|Shaleh|Ibrahim|Luth|Ismail|Ishaq|"
    r"Yakub|Yusuf|Ayyub|Syuaib|Musa|Harun|Dzulkifli|Daud|Sulaiman|Ilyas|Ilyasa|Yunus|Zakaria|Yahya|Isa|"
    r"Jibril|Mikail)" + _NAMA_LANJUTAN + r")\s+AS\b"
)
_RA_GELAR_RE = re.compile(
    r"\b((?:Abu|Abdullah|Umar|Utsman|Usman|Ali|Anas|Ibnu|Ibn|Bilal|Hasan|Husain|"
    r"Hamzah|Zaid|Muadz|Jabir|Salman|Khalid)" + _NAMA_LANJUTAN + r")\s+RA\b"
)
_RA_WANITA_RE = re.compile(
    r"\b((?:Aisyah|Fatimah|Khadijah|Hafshah|Asma|Zainab|Ummu)" + _NAMA_LANJUTAN + r")\s+RA\b"
)


def _apply_honorifics(t: str, gelar_as: str, gelar_ra: str, gelar_ra_wanita: str) -> str:
    t = _AS_GELAR_RE.sub(lambda m: f"{m.group(1)} {gelar_as}", t)
    t = _RA_WANITA_RE.sub(lambda m: f"{m.group(1)} {gelar_ra_wanita}", t)
    t = _RA_GELAR_RE.sub(lambda m: f"{m.group(1)} {gelar_ra}", t)
    return re.sub(r"\bAS\b", "Amerika Serikat", t)


def _replace_phone(m: re.Match) -> str:
    raw = m.group(0)
    if not 9 <= sum(ch.isdigit() for ch in raw) <= 15:
        return raw
    plus = "plus " if raw.startswith("+") else ""
    return plus + ", ".join(_digits_spell(g) for g in re.split(r"[- ]", raw.lstrip("+")))


def _replace_clock(m: re.Match) -> str:
    h, mn = int(m.group(2)), int(m.group(3))
    if h > 23 or mn > 59:
        return m.group(0)
    menit = f" lewat {terbilang(mn)} menit" if mn else ""
    return f"{(m.group(1) or 'pukul').strip()} {terbilang(h)}{menit}"


def _replace_rupiah(m: re.Match) -> str:
    raw = m.group(1).replace(".", "")
    dec = m.group(2)
    try:
        val = int(raw)
    except ValueError:
        return m.group(0)
    out = terbilang(val)
    if dec and int(dec) > 0:
        out += " koma " + _digits_spell(dec)
    skala = (m.group(3) or "").lower()
    if skala:
        out += " " + {"rb": "ribu", "jt": "juta"}.get(skala, skala)
    return out + " rupiah"


def _replace_date(m: re.Match) -> str:
    d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if 1 <= d <= 31 and 1 <= mo <= 12:
        return f"{terbilang(d)} {BULAN_ID[mo]} {terbilang(y)}"
    return m.group(0)


def _replace_time(m: re.Match) -> str:
    h, mn = int(m.group(1)), int(m.group(2))
    tz = (m.group(3) or "").upper()
    tz_map = {
        "WIB": "waktu Indonesia barat",
        "WITA": "waktu Indonesia tengah",
        "WIT": "waktu Indonesia timur",
    }
    base = f"pukul {terbilang(h)}" if mn == 0 else f"pukul {terbilang(h)} lewat {terbilang(mn)} menit"
    if tz in tz_map:
        base += " " + tz_map[tz]
    return base


def _replace_qs(m: re.Match) -> str:
    surah = m.group(1).strip().replace("-", " ")
    ayah = m.group(2).strip()
    if "-" in ayah:
        a1, a2 = ayah.split("-", 1)
        return f"Quran surat {surah} ayat {terbilang(int(a1))} sampai {terbilang(int(a2))}"
    return f"Quran surat {surah} ayat {terbilang(int(ayah))}"


def _replace_decimal(m: re.Match) -> str:
    whole = int(m.group(1).replace(".", ""))
    frac = m.group(2)
    return f"{terbilang(whole)} koma {_digits_spell(frac)}"


def _replace_int(m: re.Match) -> str:
    raw = m.group(0).replace(".", "")
    try:
        return terbilang(int(raw))
    except ValueError:
        return m.group(0)


def normalize_indonesian_tts(text: str) -> str:
    """Normalisasi menyeluruh teks Bahasa Indonesia & istilah Islami untuk TTS."""
    t = text.strip()

    # 1. Hapus markdown ringan
    t = re.sub(r"[*_`~#]+", "", t)

    # 2. Sitasi Al-Qur'an: QS. Al-Baqarah: 183 atau QS. Al-Baqarah: 183-185
    t = re.sub(
        r"\bQS\.?\s*([A-Za-z'\-\s]+?)\s*:\s*(\d+(?:-\d+)?)\b",
        _replace_qs,
        t,
        flags=re.IGNORECASE,
    )

    # 3. Gelar & singkatan Islami
    islamic_subs = [
        (r"\bHR\.?\s+", "hadits riwayat "),
        (r"\bSAW\.?\b", "shallallahu alaihi wasallam"),
        (r"\bSWT\.?\b", "subhanahu wa taala"),
    ]
    for pat, rep in islamic_subs:
        t = re.sub(pat, rep, t)

    t = _apply_honorifics(t, "alaihissalam", "radhiyallahu anhu", "radhiyallahu anha")

    # 3b. Perapihan fonetik kosakata Arab/Islami agar tidak patah di G2P Indonesia
    phonetic_subs = [
        (r"\bAssalamu'?alaikum\b", "assalamualaikum"),
        (r"\bWa'?alaikumussalam\b", "waalaikumussalam"),
        (r"\bMasya\s*Alla+h\b", "masya allah"),
        (r"\bInsya\s*Alla+h\b", "insya allah"),
        (r"\bAl-?Qur'?an\b", "al kuran"),
        (r"\bQur'?an\b", "kuran"),
        (r"\bSyari'?ah\b", "syariah"),
        (r"\bRaka'?at\b", "rakaat"),
        (r"\bMu'?min\b", "mukmin"),
        (r"\bNi'?mat\b", "nikmat"),
        (r"\bMa'?ruf\b", "makruf"),
        (r"\bJum'?at\b", "jumat"),
        (r"\bDo'?a\b", "doa"),
        (r"\bTa'?ala\b", "taala"),
        (r"\bIsya'?\b", "isya"),
        (r"\bDzuhur\b", "zuhur"),
        (r"\bDhuha\b", "duha"),
    ]
    for pat, rep in phonetic_subs:
        t = re.sub(pat, rep, t, flags=re.IGNORECASE)

    # 4. Mata uang Rupiah: Rp 1.850.000 atau Rp29.500.000,00
    t = re.sub(r"\bRp\.?\s*(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d{1,2}))?(?:\s*(ribu|rb|juta|jt|miliar|triliun))?\b", _replace_rupiah, t, flags=re.IGNORECASE)

    # 4b. Nomor telepon dieja per digit; harus sebelum aturan tanggal dan rentang
    t = re.sub(r"(?<![\w.,])(?:\+62|0)\d{1,3}(?:[- ]?\d{2,5}){1,4}(?!\w)", _replace_phone, t)

    # 5. Tanggal dd/mm/yyyy atau dd-mm-yyyy
    t = re.sub(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b", _replace_date, t)

    # 6. Jam: 09.00 WIB atau pukul 14:30 WIB (hindari duplikat kata 'pukul')
    t = re.sub(r"\b(?:pukul\s+)?(\d{1,2})[.:](\d{2})\s*(WIB|WITA|WIT)\b", _replace_time, t, flags=re.IGNORECASE)

    # 6b. Jam tanpa zona waktu: "jam 14.30" atau "14:30"
    t = re.sub(r"\b(jam\s+|pukul\s+)(\d{1,2})[.:](\d{2})\b", _replace_clock, t, flags=re.IGNORECASE)
    t = re.sub(r"\b()([01]\d|2[0-3]):([0-5]\d)\b", _replace_clock, t)

    # 6c. Tanda minus dan pembanding di depan angka
    t = re.sub(r"(?<![\w-])-(?=\d)", "minus ", t)
    t = re.sub(r"<\s*(?=\d|minus )", "kurang dari ", t)
    t = re.sub(r">\s*(?=\d|minus )", "lebih dari ", t)

    # 7. Singkatan umum & teknis Indonesia
    abbrev_subs = [
        (r"\bUU\s+PDP\b", "Undang Undang Pelindungan Data Pribadi"),
        (r"\bNo\.?\s*(\d+)", lambda m: f"nomor {terbilang(int(m.group(1)))}"),
        (r"(\d+(?:,\d+)?)\s*°\s*C\b", lambda m: f"{m.group(1)} derajat celcius"),
        (r"(\d+(?:,\d+)?)\s*°\s*F\b", lambda m: f"{m.group(1)} derajat fahrenheit"),
        (r"(\d+(?:,\d+)?)\s*%", lambda m: f"{m.group(1)} persen"),
        (r"\b(\d+(?:,\d+)?)\s*ms\b", lambda m: f"{m.group(1)} milidetik"),
        (r"\b(\d+(?:,\d+)?)\s*KB\b", lambda m: f"{m.group(1)} kilobait"),
        (r"\b(\d+(?:,\d+)?)\s*MB\b", lambda m: f"{m.group(1)} megabait"),
        (r"\b(\d+(?:,\d+)?)\s*GB\b", lambda m: f"{m.group(1)} gigabait"),
        (r"\b(\d+(?:,\d+)?)\s*km/jam\b", lambda m: f"{m.group(1)} kilometer per jam"),
        (r"\b(\d+(?:,\d+)?)\s*km\b", lambda m: f"{m.group(1)} kilometer"),
        (r"\b(\d+(?:,\d+)?)\s*cm\b", lambda m: f"{m.group(1)} sentimeter"),
        (r"\b(\d+(?:,\d+)?)\s*kg\b", lambda m: f"{m.group(1)} kilogram"),
        (r"\bMCU\b", "mikrokontroler"),
        (r"\bIoT\b", "internet of things"),
        (r"\bBiLED\b", "bi led"),
        (r"\bSOP\b", "es o pe"),
        (r"\bCS\b", "customer service"),
        (r"\bDP\b", "de pe"),
        (r"\bAPI\b", "e pi ai"),
        (r"\bAI\b", "e ai"),
        (r"\bGPU\b", "ge pe u"),
        (r"\bCPU\b", "ce pe u"),
        (r"\bRAM\b", "ram"),
        (r"\bWIB\b", "waktu Indonesia barat"),
        (r"\bWITA\b", "waktu Indonesia tengah"),
        (r"\bWIT\b", "waktu Indonesia timur"),
    ]
    for pat, rep in abbrev_subs:
        t = re.sub(pat, rep, t)

    # 8. Rentang angka dengan strip: 3 - 4 jam -> 3 sampai 4 jam
    t = re.sub(r"\b(\d+)\s*-\s*(\d+)\b", lambda m: f"{terbilang(int(m.group(1)))} sampai {terbilang(int(m.group(2)))}", t)

    # 9. Bilangan desimal Indonesia (18,12 -> delapan belas koma satu dua)
    t = re.sub(r"\b(\d{1,3}(?:\.\d{3})*|\d+),(\d+)\b", _replace_decimal, t)

    # 10. Bilangan bulat tersisa (termasuk pemisah ribuan 1.500)
    t = re.sub(r"\b\d{1,3}(?:\.\d{3})+\b|\b\d+\b", _replace_int, t)

    # 11. Rapikan spasi & tanda baca
    t = re.sub(r"\s+", " ", t).strip()
    if t and t[-1] not in ".!?":
        t += "."
    return t


ARABIC_BILINGUAL_PHRASES = [
    (r"\bAssalamu'?alaikum(?:\s+warahmatullahi\s+wabarakatuh)?\b", "السَّلَامُ عَلَيْكُمْ"),
    (r"\bWa'?alaikumussalam(?:\s+warahmatullahi\s+wabarakatuh)?\b", "وَعَلَيْكُمُ السَّلَامُ"),
    (r"\bBismilla+h(?:irrahmanirrahim)?\b", "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ"),
    (r"\bAlhamdulilla+h\b", "الْحَمْدُ لِلَّهِ"),
    (r"\bMasya\s*Alla+h\b", "مَا شَاءَ اللَّهُ"),
    (r"\bInsya\s*Alla+h\b", "إِنْ شَاءَ اللَّهُ"),
    (r"\bSubhanalla+h\b", "سُبْحَانَ اللَّهِ"),
    (r"\bAstaghfirulla+h\b", "أَسْتَغْفِرُ اللَّهَ"),
    (r"\bAlla+hu\s*Akbar\b", "اللَّهُ أَكْبَرُ"),
    (r"\bJazakalla+hu\s+khairan\b", "جَزَاكَ اللَّهُ خَيْرًا"),
    (r"\bSAW\.?\b", "صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ"),
    (r"\bSWT\.?\b", "سُبْحَانَهُ وَتَعَالَى"),
]

_ARABIC_SCRIPT_RE = re.compile(r"([\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]+(?:\s+[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]+)*)")


def segment_bilingual_tts(text: str) -> list[tuple[str, str]]:
    """
    Memecah teks campur Indonesia + Arab/Islami menjadi segmen [('id', ...), ('ar', ...)]
    agar frasa Arab disintesis dengan frontend lang='ar' berharakat oleh PokkaTTS.
    """
    t = re.sub(r"[*_`~#]+", "", text.strip())
    t = _apply_honorifics(t, " عَلَيْهِ السَّلَامُ ", " رَضِيَ اللَّهُ عَنْهُ ", " رَضِيَ اللَّهُ عَنْهَا ")
    for pat, ar_text in ARABIC_BILINGUAL_PHRASES:
        t = re.sub(pat, f" {ar_text} ", t, flags=re.IGNORECASE)

    parts = _ARABIC_SCRIPT_RE.split(t)
    segments: list[tuple[str, str]] = []
    for part in parts:
        chunk = part.strip(" ,;:-")
        if not chunk:
            continue
        if _ARABIC_SCRIPT_RE.fullmatch(chunk):
            if segments and segments[-1][0] == "ar":
                segments[-1] = ("ar", f"{segments[-1][1]}، {chunk}")
            else:
                segments.append(("ar", chunk))
        else:
            norm_id = normalize_indonesian_tts(chunk).rstrip(".")
            if norm_id:
                if segments and segments[-1][0] == "id":
                    segments[-1] = ("id", f"{segments[-1][1]}, {norm_id}")
                else:
                    segments.append(("id", norm_id))
    return segments or [("id", normalize_indonesian_tts(text))]


if __name__ == "__main__":
    tests = [
        "Estimasi pasang BiLED di Vario 160 adalah Rp 1.850.000, buka pukul 09.00 WIB.",
        "Dalil puasa tercantum dalam QS. Al-Baqarah: 183 dan sabda Nabi SAW atas izin Allah SWT.",
        "Akal-MCU berjalan 18,12 ms dengan ukuran 9,32 KB pada tanggal 25/12/2026 patuh UU PDP No. 27.",
    ]
    for s in tests:
        print("IN :", s)
        print("OUT:", normalize_indonesian_tts(s))
        print()
