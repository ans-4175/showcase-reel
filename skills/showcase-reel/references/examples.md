# Example requests

Each line is something a user might say, and the change it needs. Change the plan, then preview again.

## Camera

| Request | Change |
|---|---|
| "Lebih pelan." / "Slower." | `duration` × 1.3, or add a part to the tour |
| "Lebih cepat." / "Snappier." | `duration` × 0.75; shorten captions first |
| "Jangan miring." / "No tilt." | `tour.tilt: 0` |
| "Kurangi blur." / "Less blur." | `tour.blur: 2` |
| "Blur-nya kurang terasa." / "Stronger focus." | `tour.blur: 8` |
| "Zoom-nya kejauh." / "Don't zoom in so far." | `tour.focus_scale: 1.6` |
| "Langsung ke kartu pertama." / "Start on the first card." | keyframes: first keyframe on the part at `focus_scale` |
| "Berhenti di kartu terakhir, jangan tarik balik." / "End on the last card." | keyframes without the pull-back |
| "Urutannya dibalik." / "Visit them in the other order." | `tour.order` reversed |
| "Miringnya boleh lebih." / "More tilt, I like it." | `tour.tilt: 14`; say that text starts to lean |

## Picture

| Request | Change |
|---|---|
| "Pakai warna brand kami." / "Use our brand colors." | `tokens.canvas` from the brand (keep it dark and neutral), `tokens.font` |
| "Tolong sembunyiin popup cookie." / "Hide the cookie popup." | `--hide ".cookie-banner"` on the capture or live command |
| "Bagian yang ini, bukan." / "Focus this part instead." | Change the `parts` entry, or its selector |
| "Videonya buat X." / "Make it for X." | `"ratio": "16:9"`; the title column is narrow, so shorten the title |

## Text

| Request | Change |
|---|---|
| "Judulnya kepanjangan." / "The title is too long." | One sentence, three lines at 80 px. Put the rest in the opening caption |
| "Caption-nya ngulang yang di layar." / "The caption repeats the screen." | Write the benefit or the step, not the label on the screen |
| "Tambahin caption di bagian akhir." / "Add a caption at the end." | The closing caption comes from the last line of `tour.captions` |

## Deliverables

| Request | Change |
|---|---|
| "Buat draft dulu." / "Show me a draft first." | `--draft` |
| "Bikin versi web." / "Make a web version." | `--web` |
| "Video ini dipasang di landing page." / "Put it on the landing page." | `--web`; copy `name-web/` into the site and the `<div class="reel">` block into the page |
| "Bikin video di project produk, pasang di project marketing." / "Make it in the product repo, use it in the marketing site." | Run in the product folder; move only `name-web/` to the marketing site |
| "Untuk repo klien." / "This is a client repo." | Nothing is added to the repo; outputs go to the `--out` folder, so put it outside the repo or in an ignored folder |
