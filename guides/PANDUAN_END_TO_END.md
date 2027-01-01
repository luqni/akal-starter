# Peta starter Akal

Pilih jalur sesuai hasil yang ingin Anda buat. Setiap starter dapat dicoba terpisah. Belum ada satu perintah yang menjalankan ketujuh keluarga model sekaligus.

| Tujuan | Model | Mulai di sini |
| --- | --- | --- |
| Chat lokal di laptop | Akal-1B | [Ollama](../ollama/Modelfile.akal-1b) dan [README, cara 2](../README.md) |
| Chat di perangkat terbatas | Akal-Nano-270M | [Panduan HP](PANDUAN_HP_ANDROID_IOS.md) |
| Chat bertema keislaman | Akal-Islamic-1B | [Konfigurasi Ollama](../ollama/Modelfile.akal-islamic) |
| Tanya jawab dokumen | Akal-Embed-Indo + Akal-1B | [Panduan RAG](PANDUAN_IMPLEMENTASI_RAG.md) |
| Transkripsi rekaman | Akal-STT-ID | [README, cara 6](../README.md) |
| Membacakan teks atau jawaban chat | Akal-Voice-ID + Akal-1B untuk chat | [Voice Studio](../voice/) |
| Inferensi di mikrokontroler | Akal-MCU | [Panduan IoT dan C99](PANDUAN_MCU_IOT.md) |

Untuk contoh layanan pelanggan lewat pesan teks, lihat [CS WhatsApp](PANDUAN_CS_WHATSAPP.md).

## Praktik empat model — dari rekaman ke jawaban lisan

Gunakan Bash dari folder utama repositori. Selesaikan cara 6 di README dengan merekam “Jam berapa Toko Berkah Nusantara buka?” hingga menghasilkan `hasil.json`. Siapkan internet untuk instalasi dan unduhan pertama tiap modul.

### 1. Periksa pertanyaan dari Akal-STT-ID

```bash
pertanyaan=$(python3 -c 'import json; print(json.load(open("hasil.json"))["text"].strip())')
printf '%s\n' "$pertanyaan"
```

Jika kosong atau nama toko keliru, rekam ulang dan perbarui `hasil.json` sebelum melanjutkan. Jalankan langkah berikut di terminal yang sama.

### 2. Cari informasi dengan Akal-Embed-Indo dan jawab dengan Akal-1B

```bash
bash web-rag/run_rag.sh --cli --doc "$PWD/web-rag/contoh_dokumen/panduan_umkm.txt" --q "$pertanyaan"
```

Periksa bagian **Jawaban** dan **Sumber Terkait**. Menurut [dokumen contoh](../web-rag/contoh_dokumen/panduan_umkm.txt), toko buka Senin sampai Sabtu pukul 08.00–17.00 WIB. Periksa hari dan jam sebelum membacakan jawaban.

### 3. Bacakan jawaban dengan Akal-Voice-ID

CLI RAG menampilkan jawaban bersama log dan sumber. Salin hanya kalimat jawaban yang sudah diperiksa, lalu tempel sebagai satu baris saat diminta.

```bash
read -r -p "Tempel jawaban toko lalu tekan Enter > " jawaban
bash voice/run_voice.sh --cli "$jawaban" -o "$PWD/jawaban.wav"
```

Buka `jawaban.wav` di pemutar audio. Cocokkan pengucapan jam dengan dokumen sumber. Tahap penyalinan jawaban ini masih manual.
