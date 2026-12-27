# showcase-reel

Skill untuk bikin video showcase pendek dari satu layar produk. Videonya 9:16 untuk Reels, TikTok, dan Shorts, atau 16:9 untuk X dan YouTube. Kamera mulai dari seluruh layar, mendekat ke bagian demi bagian dengan blur fokus, lalu kembali. Ada judul dan caption yang berganti mengikuti kamera. Hasilnya MP4.

- **Layar asli, bukan rebuild.** Halaman hidup difilm lewat anoa dengan animasinya, atau pakai tangkapan layar.
- **Bisa diulang persis.** Semua gerak adalah fungsi waktu, ditangkap frame per frame, lalu ffmpeg.
- **Tidak menambah berkas ke proyek lo.** Mode halaman hidup menyuntik panggung saat runtime saja.
- **Dipanggil manual.** `/skill:showcase-reel` di pi. Skill ini berat dan lama, jadi tidak jalan sendiri.

*English: a skill that turns a product screen into a short showcase reel (9:16 or 16:9) with a camera tour, depth of field, titles and captions, rendered frame by frame into MP4. It films the real page through anoa or a screenshot you supply, and adds nothing to your project.*

## Butuh

`anoa`, `ffmpeg`, `python3`. Untuk halaman hidup juga Playwright untuk Python. Cek: `anoa --version`, `ffmpeg -version`.

## Pasang

```bash
git clone https://github.com/ans-4175/showcase-reel ~/workspaces/showcase-reel
cd ~/workspaces/showcase-reel && ./install.sh
```

`install.sh` membuat symlink ke `~/.agents/skills/showcase-reel` dan `~/.claude/skills/showcase-reel`. `./install.sh --uninstall` untuk melepas.

## Cara pakai

Di pi atau Claude Code, buka folder proyek lo, lalu:

> /skill:showcase-reel bikin video showcase bagian pricing dari http://localhost:5173, dua bagian: paket dan FAQ. Untuk Reels.

Skill-nya akan menanyakan yang kurang, menangkap layar, menulis rencana, menampilkan tiga bingkai pratinjau, lalu merender setelah lo setuju.

Sendiri, tanpa agent, tiga perintah:

```bash
S=~/workspaces/showcase-reel/skills/showcase-reel/scripts
python3 $S/anoa_capture.py --url https://contoh.app/harga --out shots --size 1440x900 --scale 2 \
  --name pricing --measure "paket=.plans" --measure "faq=.faq"      # tangkap layar + ukur bagian
python3 $S/build_stage.py plan.json --out out                        # rencana jadi panggung
python3 $S/render_stage.py out/stage.html --stills 1,3.4,5.4         # tiga bingkai pratinjau
python3 $S/render_stage.py out/stage.html --clip pricing --web       # video + versi web
```

Halaman hidup, satu perintah:

```bash
python3 $S/film_live.py --url http://localhost:5173/ --section ".pricing" \
  --parts "paket=.plans" --parts "faq=.faq" --tour paket,faq \
  --captions "Harga yang jelas.|Tiga paket.|Pertanyaan umum.|Coba 14 hari." \
  --title "Harga yang mudah dipilih." --out out/harga --clip harga
```

## Contoh

`examples/plan.json` adalah rencana lengkap untuk halaman demo di `examples/demo/app.html`. Jalankan demo dengan `python3 -m http.server 8770 -d examples/demo`, tangkap dengan `anoa_capture.py --url http://127.0.0.1:8770/app.html#ui --out examples/shots --size 1440x900 --scale 2 --name ui-desktop --wait 4000 --measure "catat=.card[data-part=\"1\"]" --measure "bagi=.card[data-part=\"2\"]"`, lalu `build_stage.py examples/plan.json --out examples/out` dan `render_stage.py examples/out/stage.html --clip contoh`.

## Struktur

```
skills/showcase-reel/
  SKILL.md              alur kerja: brief, tangkap, rencana, pratinjau, ubah, render, cek
  references/           desain default, kamera, sumber gambar, output, contoh permintaan
  scripts/              anoa_capture.py, film_live.py, build_stage.py, render_stage.py
  assets/               camera.js, live.js, stage.html, embed.html
examples/               rencana contoh dan halaman demo
```

## Desain default

Namanya Etalase: panggung gelap, layar sebagai objek yang terang dan berbayang, kamera tur dari seluruh layar ke bagian demi bagian, blur kedalaman di luar sasaran, kemiringan 7 derajat hanya saat kamera dekat, dan teks di zona aman platform. Rinciannya di `skills/showcase-reel/references/design.md`, termasuk enam tampilan lain yang sudah dicoba dan ditolak.

## Status

Sudah diuji pada 26 sampai 27 Des 2026 di macOS dengan halaman demo: mode gambar (tangkapan anoa skala 2, panggung, still, klip 7,4 detik 30 fps, preset web) dan mode halaman hidup (jam palsu lewat CDP anoa, animasi masuk, klip). Belum diuji pada situs nyata dan belum ada suara.

**Suara.** Skill ini merender video tanpa suara. Untuk narasi atau musik, buat treknya dengan skill `media-use`, lalu gabungkan: `ffmpeg -i nama.mp4 -i suara.m4a -c:v copy -c:a aac -shortest keluar.mp4`. Baris narasi diambil dari caption di rencana.

## Lisensi dan atribusi

MIT. Lihat `LICENSE`. Skill ini dibuat dengan mempelajari beberapa proyek open source; daftar dan peran masing-masing ada di `NOTICE.md`. Yang utama: [firmanjp/ui-video-showcase](https://github.com/firmanjp/ui-video-showcase).
