# Artwork & attribution

Aset gambar Jane Doe berasal dari
[Jane Doe · Zenless Zone Zero Wiki](https://zenless-zone-zero.fandom.com/wiki/Jane_Doe)
(HoYoverse / COGNOSPHERE).

| File | Sumber | Dipakai di |
| --- | --- | --- |
| `jane-banner.webp` | *Potential Vision — Jane Doe* (2100×1080) | di-embed ke `header.svg` oleh `scripts/header.py` |
| `jane-icon.webp` | *Agent Jane Doe Icon* (283×307) | `header.svg`, `about.svg`, dan footer README |
| `jane-videtron.webp` | *Agent Combat Intel: Jane — Zenless Zone Zero* (640×312, 15 fps, full 51,5 detik, WebP animasi) | di-embed ke `footer-frame.svg` |
| `header.svg` | dibuat lokal (`scripts/header.py`) | poster utama |
| `about.svg`, `work-*.svg` | dibuat lokal (`scripts/cards.py`) | panel About dan kartu Selected work |
| `chess.svg` | dibuat lokal (`scripts/chess_contrib.py`) | papan kontribusi |
| `footer-frame.svg` | dibuat lokal (`scripts/footer_frame.py`) | bezel videtron + klip Jane Doe di footer |

## Video footer

Klip footer diambil dari video YouTube resmi
[Agent Combat Intel: Jane | Zenless Zone Zero](https://www.youtube.com/watch?v=K8GwFd3rSSU)
durasi penuh 51,5 detik, lalu di-crop ke rasio layar 2.05:1 dan dikompres
menjadi WebP animasi 640×312 15 fps supaya ukurannya tetap masuk akal untuk
README. Hasilnya disimpan sebagai `assets/jane-videtron.webp` dan di-embed
sebagai base64 ke `assets/footer-frame.svg`, jadi bezel dan klipnya tidak
terpisah dan README tidak bergantung pada hotlink.

```bash
ffmpeg -i source.webm -an \
  -vf "crop=1640:800:140:140,scale=640:312:flags=lanczos,fps=15" \
  -c:v libwebp_anim -loop 0 -q:v 42 -compression_level 6 -preset picture \
  assets/jane-videtron.webp
```

Semua gambar sudah dikompres ke WebP lalu disimpan **lokal** di repo supaya
README tidak bergantung pada hotlink pihak ketiga.

Regenerate setelah mengganti artwork:

```bash
python3 scripts/header.py        # -> assets/header.svg
python3 scripts/cards.py         # -> assets/about.svg + assets/work-*.svg
python3 scripts/chess_contrib.py --out assets/chess.svg
python3 scripts/footer_frame.py  # -> assets/footer-frame.svg
```

> Relative image paths in `README.md` carry a `?v=N` suffix. Bump it whenever an
> asset changes, otherwise GitHub's camo proxy keeps serving the cached copy.

> Proyek fan — bukan afiliasi resmi HoYoverse.
