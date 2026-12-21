# Artwork & attribution

Aset gambar Jane Doe berasal dari
[Jane Doe · Zenless Zone Zero Wiki](https://zenless-zone-zero.fandom.com/wiki/Jane_Doe)
(HoYoverse / COGNOSPHERE).

| File | Sumber | Dipakai di |
| --- | --- | --- |
| `jane-banner.webp` | *Potential Vision — Jane Doe* (2100×1080) | di-embed ke `header.svg` oleh `scripts/header.py` |
| `jane-icon.webp` | *Agent Jane Doe Icon* (283×307) | `header.svg`, `about.svg`, dan footer README |
| `jane-railway.webp` | *Railway Transportation* (480×234, WebP animasi) | di-embed ke `footer-frame.svg` |
| `header.svg` | dibuat lokal (`scripts/header.py`) | poster utama |
| `about.svg`, `work-*.svg` | dibuat lokal (`scripts/cards.py`) | panel About dan kartu Selected work |
| `chess.svg` | dibuat lokal (`scripts/chess_contrib.py`) | papan kontribusi |
| `footer-frame.svg` | dibuat lokal (`scripts/footer_frame.py`) | bezel videtron + GIF Jane Doe di footer |

## GIF footer

GIF footer diunduh dari GIPHY lalu disimpan sebagai `assets/jane-railway.webp`
dan di-embed sebagai base64 ke `assets/footer-frame.svg`, jadi bezel dan
GIF-nya tidak terpisah dan README tidak bergantung pada hotlink.

- [Jane Doe · Zenless Zone Zero](https://giphy.com/gifs/zzz-jane-doe-zenlesszonezero-z1cQsP01hYb4DrK9Rz) — GIPHY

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
