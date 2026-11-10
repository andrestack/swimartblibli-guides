"""Build the chlorinator/pump-out guide page, its PDF and QR code, and refresh the green pool page and PDF.

Run from the repo root: python3 source/build_chlorinator.py <ubuntu-woff2-dir>
<ubuntu-woff2-dir> holds ubuntu-latin-{400,500,700}-normal.woff2 (from @fontsource/ubuntu) so the PDFs embed Ubuntu.
"""
import os, re, sys
import qrcode
from playwright.sync_api import sync_playwright

FONTS = sys.argv[1]
SITE = 'https://swimartblibli-guides.hinterlandweb.com'
NAVCSS = '''
.guide-nav { display: flex; justify-content: space-between; gap: 12px; margin-bottom: 14px; }
.guide-nav a { color: #FFFFFF; font-weight: 500; text-underline-offset: 3px; min-height: 44px; display: inline-flex; align-items: center; }
.guide-nav a:focus-visible { outline: 3px solid #F7C935; outline-offset: 3px; }
a.phone { text-decoration: none; display: inline-block; }
@media print { .guide-nav { display: none; } }
'''


def site_page(src, pdf, link_chlorinator=False):
    """Same transform as build_site.py: nav bar, tel link, favicon and full document shell."""
    s = open(src).read()
    i = s.index('</style>') + len('</style>')
    head, body = s[:i], s[i:]
    head = head.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', '').replace('</style>', NAVCSS + '</style>')
    nav = f'<nav class="guide-nav" aria-label="Guide"><a href="/">All guides</a><a href="/pdf/{pdf}">Download PDF</a></nav>\n    '
    assert body.count('<div class="cover-top">') == 1
    body = body.replace('<div class="cover-top">', nav + '<div class="cover-top">', 1)
    body = body.replace('<div class="phone">(07) 5356 9448</div>', '<a class="phone" href="tel:+61753569448">(07) 5356 9448</a>')
    if link_chlorinator:
        old = 'Our Chlorinator or Pump Out of Action guide'
        assert body.count(old) == 1
        body = body.replace(old, 'Our <a href="/chlorinator">Chlorinator or Pump Out of Action guide</a>')
    return ('<!doctype html>\n<html lang="en-AU">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n<meta name="theme-color" content="#2878B8">\n'
            + head.strip() + '\n</head>\n<body>\n' + body.strip() + '\n</body>\n</html>\n')


def render_pdf(src, out, pg):
    faces = ''.join(f'@font-face{{font-family:"Ubuntu";font-weight:{w};src:url("file://{os.path.abspath(FONTS)}/ubuntu-latin-{w}-normal.woff2") format("woff2");}}' for w in (400, 500, 700))
    html = re.sub(r'<link[^>]*fonts\.g[^>]*>\n?', '', open(src).read())
    tmp = '/tmp/print-' + os.path.basename(src)
    open(tmp, 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{faces}</style>{html}</head></html>')
    pg.goto('file://' + tmp)
    pg.wait_for_timeout(800)
    pg.emulate_media(media='print')
    pg.pdf(path=out, format='A4', print_background=True, prefer_css_page_size=True)


jobs = [('source/chlorinator-guide.html', 'chlorinator', 'Chlorinator-Pump-Out-Guide.pdf', False),
        ('source/green-pool-guide.html', 'green-pool', 'Green-Pool-Recovery-Guide.pdf', True)]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    for src, slug, pdf, link in jobs:
        os.makedirs(slug, exist_ok=True)
        open(f'{slug}/index.html', 'w').write(site_page(src, pdf, link))
        render_pdf(src, f'pdf/{pdf}', pg)
    b.close()

qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=24, border=4)
qr.add_data(f'{SITE}/chlorinator')
qr.make(fit=True)
qr.make_image(fill_color=(19, 74, 120), back_color=(255, 255, 255)).convert('RGB').save('qr/QR-Chlorinator-Guide.png')
print('built')
