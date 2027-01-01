#!/usr/bin/env python3
"""Uji normalizer teks Akal-Voice-ID (tanpa memuat model)."""

from normalizer_id import normalize_indonesian_tts as norm
from normalizer_id import segment_bilingual_tts as segmen

ARAB_AS = "عَلَيْهِ السَّلَامُ"
ARAB_RA = "رَضِيَ اللَّهُ عَنْهُ"
ARAB_RA_WANITA = "رَضِيَ اللَّهُ عَنْهَا"


def test_singkatan_as_ra():
    assert norm("Ekspor ke AS naik 5%.") == "Ekspor ke Amerika Serikat naik lima persen."
    assert norm("PT Maju RA Kartini.") == "PT Maju RA Kartini."
    assert norm("Nabi Musa AS.") == "Nabi Musa alaihissalam."
    assert norm("Umar bin Khattab RA.") == "Umar bin Khattab radhiyallahu anhu."
    assert norm("Aisyah RA.") == "Aisyah radhiyallahu anha."

    assert all(lang == "id" for lang, _ in segmen("Ekspor ke AS naik 5%."))
    assert all(lang == "id" for lang, _ in segmen("PT Maju RA Kartini."))
    assert ("ar", ARAB_AS) in segmen("Kisah Nabi Yusuf AS.")
    assert ("ar", ARAB_RA) in segmen("Dari Abu Hurairah RA.")
    assert ("ar", ARAB_RA_WANITA) in segmen("Dari Khadijah RA.")


def test_angka():
    kasus = {
        "Harga Rp 2,5 juta.": "Harga dua koma lima juta rupiah.",
        "Rp 250.000": "dua ratus lima puluh ribu rupiah.",
        "Hubungi 0812-3456-7890.": "Hubungi nol delapan satu dua, tiga empat lima enam, tujuh delapan sembilan nol.",
        "Buka jam 14:30.": "Buka jam empat belas lewat tiga puluh menit.",
        "Mulai 08:00.": "Mulai pukul delapan.",
        "Buka pukul 09.00 WIB.": "Buka pukul sembilan waktu Indonesia barat.",
        "Berat 5 kg, jarak 10 km/jam.": "Berat lima kilogram, jarak sepuluh kilometer per jam.",
        "Suhu -5 derajat.": "Suhu minus lima derajat.",
        "Stok <5 atau >3.": "Stok kurang dari lima atau lebih dari tiga.",
        "Tunggu 3-4 hari.": "Tunggu tiga sampai empat hari.",
    }
    for masukan, harapan in kasus.items():
        assert norm(masukan) == harapan, f"{masukan!r} -> {norm(masukan)!r}"


if __name__ == "__main__":
    gagal = 0
    for uji in (test_singkatan_as_ra, test_angka):
        try:
            uji()
            print("LULUS", uji.__name__)
        except AssertionError as e:
            gagal += 1
            print("GAGAL", uji.__name__, e)
    if gagal:
        raise SystemExit(1)
    print("ALL_AKAL_VOICE_TEXT_TESTS_PASSED")
