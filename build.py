#!/usr/bin/env python3
"""
Build the Free Samourai clemency dossier PDF.

  ./build.py            # build dossier.pdf (and poster.pdf if present)

Signatures are generated from signers/*.asc — each a PGP clear-signed copy
of the canonical statement, containing Name:, Role: and Fingerprint: lines.
To add a signatory: drop a new .asc file in signers/ and re-run this script.
No signature is invented; the page shows exactly what is in signers/.
"""
import glob
import html
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(HERE, "logo.svg")
CHROME = os.environ.get("CHROME", "google-chrome")


def logo_svg():
    with open(LOGO, encoding="utf-8") as f:
        return f.read().strip()


def field(text, name, default=""):
    m = re.search(rf"^{name}\s*:\s*(.+)$", text, re.I | re.M)
    return m.group(1).strip() if m else default


def render_signers():
    files = sorted(glob.glob(os.path.join(HERE, "signers", "*.asc")))
    # Files named example*.asc are placeholders shown only until a real
    # signature exists. As soon as one real signer is added, they drop out.
    real = [f for f in files if not os.path.basename(f).startswith("example")]
    files = real if real else files
    if not files:
        return ('<p class="mono muted" style="font-size:10px;">'
                "No signatures yet. Add signers/&lt;handle&gt;.asc and rebuild."
                "</p>")
    cards = []
    for path in files:
        with open(path, encoding="utf-8") as f:
            raw = f.read().strip()
        name = field(raw, "Name", "[ unnamed ]")
        role = field(raw, "Role", "")
        fp = field(raw, "Fingerprint", "")
        cards.append(
            '<div class="signer">'
            f'<div class="r1"><span class="nm">{html.escape(name)}</span>'
            f'<span class="rl">{html.escape(role)}</span></div>'
            + (f'<div class="fp">PGP {html.escape(fp)}</div>' if fp else "")
            + f"<pre>{html.escape(raw)}</pre></div>"
        )
    # two-column layout: split into left/right
    mid = (len(cards) + 1) // 2
    left, right = cards[:mid], cards[mid:]
    return ('<div class="row"><div>' + "".join(left)
            + '</div><div>' + "".join(right) + "</div></div>")


def build_html(template, out):
    with open(template, encoding="utf-8") as f:
        doc = f.read()
    doc = doc.replace("__LOGO__", logo_svg())
    doc = doc.replace("<!--SIGNERS_INJECT-->", render_signers())
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)
    return out


def to_pdf(html_path, pdf_path):
    cmd = [CHROME, "--headless=new", "--no-sandbox", "--disable-gpu",
           "--no-pdf-header-footer", f"--print-to-pdf={pdf_path}",
           "--virtual-time-budget=4000", f"file://{os.path.abspath(html_path)}"]
    subprocess.run(cmd, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    # dossier
    html_out = build_html(os.path.join(HERE, "dossier.template.html"),
                          os.path.join(HERE, "dossier.html"))
    to_pdf(html_out, os.path.join(HERE, "dossier.pdf"))
    print("built dossier.pdf")
    # poster (optional; logo-injected the same way)
    tmpl = os.path.join(HERE, "poster.template.html")
    if os.path.exists(tmpl):
        p = build_html(tmpl, os.path.join(HERE, "poster.html"))
        to_pdf(p, os.path.join(HERE, "poster.pdf"))
        print("built poster.pdf")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        sys.exit(f"render failed: {e}")
