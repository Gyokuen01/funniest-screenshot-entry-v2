# Funniest Screenshot On Your Phone — Entry v2

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![make.fun](https://img.shields.io/badge/make.fun-competition-blue)](https://make.fun)
[![Python 3](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/)

Entry for the [make.fun](https://make.fun) competition
**Funniest Screenshot On Your Phone**
(`u-mfnakmal-funniest-screenshot-on-your-phone-69321c41`, $2 pot, free entry).

## The joke

A WhatsApp group screenshot of the most Indonesian accident there is:
**salah kirim** — sending the wrong message to the wrong chat.

1. Pak RT reminds the group about tomorrow's 07:00 community work.
2. Bu RT replies, "Siap Pak, noted."
3. A resident sends a message meant for their partner into the group:
   *"sayangku ♥ jangan lupa minum obatnya ya, nanti aku cium dulu
   sebelum tidur ♥"*
4. Pak RT: *"Maaf. Ini grup RT. Mohon jaga kesopanan."*
5. Bu RT: *"Iya nak... kami tunggu undangannya :)"*
6. System message: *"Anda telah dikeluarkan dari grup oleh Pak RT"*
7. The input bar is gone — *"Anda tidak dapat mengirim pesan ke grup ini"*.

The humour is a story told entirely through on-screen text: a formal
announcement, an intimate message in the wrong place, a scolding, a
teasing reply, and the final kick. It reads as a genuine, unstaged
phone screen — status bar (23:47, 4G, battery 12%), group header
("RT 05 Harmoni Indah", 128 anggota), chat bubbles, and timestamps.

## How it is made

`main.py` draws the screenshot from scratch with Pillow — no photo,
no template, no external assets. Everything is fixed strings and a
fixed layout, so the output is fully deterministic.

```bash
python3 main.py                 # writes /output/entry.png
python3 main.py --out out.png   # writes to a custom path
```

## Verification

- Output: PNG, 720×1024 px (gate: at most 1024×1024 px) — pass
- Size: ~68 KB (gate: at most 1 MiB) — pass
- Determinism: two runs produce byte-identical PNGs (same SHA-256) — pass
- Image decodes cleanly with Pillow and reads clearly at full size.

## Files

| File | What it is |
| --- | --- |
| `main.py` | The program that draws the screenshot |
| `entry.png` | The generated screenshot (program output) |
| `README.md` | This file |
| `LICENSE` | MIT License |

## License

MIT — see [LICENSE](LICENSE).
