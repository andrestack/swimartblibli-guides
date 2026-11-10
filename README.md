# Swimart Bli Bli pool guides

Static site of customer guides, served at https://swimartblibli-guides.hinterlandweb.com

- `/` index of guides
- `/plunge-pool`, `/green-pool`, `/chlorinator`, `/heat-pump`, `/stains`, `/naked-pool` guide pages (print to A4 cleanly)
- `/pdf/` downloadable A4 PDFs

No build step. Vercel deploys on every push to `main`.

## Repo layout

- `source/` — master guide files (standalone HTML), the index page, and the scripts used to build the site and render the A4 PDFs
- `qr/` — print-ready QR codes for the index and each guide
- `pdf/` — the published PDFs

`source/build_chlorinator.py` rebuilds the chlorinator guide page, its PDF and QR code, and the green pool page and PDF (which link to it).
