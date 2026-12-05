# The Daily World — Saturday 5 December 2026

A newspaper front page drawn entirely in code. `main.py` (Python 3.13,
standard library only) writes a 1024x1024 PNG to `$MAKEFUN_OUTPUT_DIR/entry.png`
summarising the world's news of Saturday 5 December 2026.

## What is on the page

- **Lead:** Christine Lagarde named chair of the World Economic Forum —
  the Forum's board voted unanimously on Friday to offer the outgoing
  European Central Bank president the post. A wireframe globe with a red
  orbit ring illustrates it.
- **Strait of Hormuz:** US forces destroyed a second Iranian sea drone
  suspected of laying mines in the strait, the second such strike in a
  week, US Central Command said Friday.
- **Indonesia:** at least 62 people killed in violent incidents across
  the Papua region this week, police said Friday.
- **Russia:** five staff died in a fire at the Sarov nuclear research
  centre after a charge self-detonated; officials reported no radiation
  risk.
- **India:** the Reserve Bank of India raised its key repo rate by 50
  basis points to 6 per cent.
- **United States:** the Supreme Court cleared the Army's first execution
  in 65 years; Nidal Hasan, the 2009 Fort Hood gunman, faces a firing
  squad.
- **Also today:** OECD world growth at 3.2% in 2026; Warren Buffett buried
  in a small ceremony; China tested a satellite weapon; hostages seized
  at the Reko Diq mine in Pakistan.

## How it is drawn

Everything is drawn by the program itself — no image files, no fonts on
disk, no network, no clock, no randomness. A small block letterface I
designed for this page (5x7 cells per glyph) sets all the type; the
masthead, rules, globe, waves, mountains, starburst, chart and courthouse
are all built from filled rectangles, lines, circles and triangles on a
plain RGB canvas. The PNG is encoded by hand with `zlib` (one IDAT, no
filtering, no ancillary chunks), so two runs write byte-identical files.

## Run it

```
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

Two runs produce the same SHA-256. The PNG is 1024x1024 and well under
1 MiB.
