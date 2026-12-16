"""Build The 2027 Money Map ebook as a PDF.

Usage:  python3 build.py
Output: output/The-2027-Money-Map.pdf
"""
import re
import html
from pathlib import Path

import markdown
from pypdf import PdfReader, PdfWriter
import subprocess

from illustrations import ILLUSTRATIONS, cover_art, G, GOLD

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

TITLE = "The 2027 Money Map"
SUBTITLE = "15 Real Side Hustles That Can Make You ₦40k Every Week"
AUTHOR = ""  # put the author or brand name here; leave empty to hide it

# key: (label, start cost, first money, difficulty 1-5, best for, mode, math rows, note)
HUSTLES = {
    "01-lunch-packs": ("Food", "₦56k – ₦93k", "Week 1", 3, "Good cooks near offices, shops or sites", "Offline",
                       [("Lunch packs: 50 a week × ₦800", 40000)], "Plus weekend small chops orders on top"),
    "02-zobo-drinks": ("Drinks", "₦46k – ₦79k", "Week 1", 2, "Students, mums, anyone clean and consistent", "Offline",
                       [("Zobo: 80 bottles × ₦400", 32000), ("Kunu aya: 20 bottles × ₦400", 8000)], "One event order can cover most of the week"),
    "03-laundry": ("Service", "₦53k – ₦88k", "Week 1 – 2", 3, "Organised people near estates and offices", "Offline",
                   [("12 regular customers × ₦3,000", 36000), ("1 short-let apartment", 4000)], "Monthly packages make it predictable"),
    "04-pos": ("Finance", "₦190k – ₦545k", "Day 1", 3, "People with capital and a busy location", "Offline",
               [("Withdrawals & transfers (≈240 × ₦150)", 36000), ("Airtime, data & bills", 4000)], "Location decides everything"),
    "05-gas-delivery": ("Delivery", "₦8k – ₦73k", "Week 1", 2, "Strong, reliable people with little capital", "Offline",
                        [("25 refills × ₦1,600 net fee", 40000)], "Batch your trips to keep transport low"),
    "06-thrift": ("Fashion", "₦41k – ₦82k", "Week 1", 2, "Fashion lovers who are good with a camera", "Online + market",
                  [("15 pieces × ₦3,000 profit", 45000)], "Fixed weekly \"drops\" create buzz"),
    "07-hair": ("Beauty", "₦45k – ₦100k (with skill)", "Week 1 – 2", 4, "Skilled, patient hands", "Offline + content",
                [("2 braiding clients × ₦12,000", 24000), ("2 wig revamps × ₦6,000", 12000), ("1 kids' style", 5000)], "Festive seasons can triple this"),
    "08-cleaning": ("Service", "₦58k – ₦105k", "Week 1 – 2", 3, "Hardworking, trustworthy, detail-minded", "Offline",
                    [("1 deep clean (profit)", 22000), ("2 regular / short-let cleans × ₦9,000", 18000)], "One post-construction job can pay the whole week"),
    "09-lessons": ("Education", "₦13k – ₦30k", "Week 2 – 3", 2, "Graduates, corps members, students", "Offline + online",
                   [("4 home lesson children (≈₦40k/month each)", 40000)], "Group JAMB classes raise earnings per hour"),
    "10-gifts": ("Creative", "₦45k – ₦83k", "Week 1 – 2", 3, "Creative, organised people who love details", "Online + delivery",
                 [("3 surprise packages × ₦10,000", 30000), ("4 personalised items × ₦2,500", 10000)], "Valentine's week can be 3–5× this"),
    "11-accessories": ("Retail", "₦59k – ₦117k", "Week 1", 2, "Gadget lovers with a big network", "Online + offline",
                       [("20 items × ₦2,000 profit", 40000)], "Power banks & rechargeable fans move fast"),
    "12-social-media": ("Digital", "₦8k – ₦45k", "Week 2 – 4", 3, "Creative people who live on social media", "Online",
                        [("3 clients × ₦60,000/month (weekly share)", 42000)], "Monthly retainers = predictable income"),
    "13-video-ugc": ("Digital", "₦30k – ₦70k", "Week 2 – 4", 3, "TikTok-savvy creators and patient editors", "Online",
                     [("1 UGC video (local brand)", 20000), ("4 short video edits × ₦5,000", 20000)], "One foreign client can pay in dollars"),
    "14-canva-design": ("Digital", "₦8k – ₦15k", "Week 1 – 2", 2, "People with an eye for nice things", "Online",
                        [("6 flyers × ₦5,000", 30000), ("1 logo", 10000)], "Templates can become passive income"),
    "15-virtual-assistant": ("Remote", "₦15k – ₦40k (with laptop)", "Week 3 – 6", 4, "Organised, good writers with stable internet", "Online",
                             [("$40 a week (8 hrs × $5) ≈", 55000)], "First client is the hardest; then it compounds"),
}

SPECIAL_KICKER = {"00-intro": "Introduction", "16-money-map": "Your plan",
                  "17-customers-money": "The skills", "18-closing": "Before you go"}


def naira(n):
    return f"₦{n:,.0f}"


def math_chart(rows, note):
    total = sum(v for _, v in rows)
    scale = max(total, 40000)
    w, label_w, bar_w, row_h = 520, 0, 360, 44
    items = rows + [("Your week", total)]
    h = len(items) * row_h + 34
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" class="chart" role="img" '
           f'aria-label="Weekly income breakdown totalling {naira(total)}">']
    target_x = 40000 / scale * bar_w
    for i, (label, v) in enumerate(items):
        y = i * row_h + 8
        is_total = i == len(items) - 1
        bw = max(v / scale * bar_w, 6)
        fill = GOLD if is_total else G
        out.append(f'<text x="0" y="{y+12}" font-size="13" font-weight="{800 if is_total else 500}" fill="#1C2B24">{html.escape(label)}</text>')
        out.append(f'<rect x="0" y="{y+18}" width="{bar_w}" height="14" rx="4" fill="#EEF2EF"/>')
        out.append(f'<rect x="0" y="{y+18}" width="{bw:.1f}" height="14" rx="4" fill="{fill}"/>')
        out.append(f'<text x="{bar_w+12}" y="{y+30}" font-size="15" font-weight="800" fill="#1C2B24">{naira(v)}</text>')
    ty = len(items) * row_h + 4
    out.append(f'<line x1="{target_x:.1f}" y1="6" x2="{target_x:.1f}" y2="{ty}" stroke="#E0573A" stroke-width="2" stroke-dasharray="4 4"/>')
    out.append(f'<text x="{target_x:.1f}" y="{ty+18}" font-size="12" font-weight="700" fill="#B23D22" text-anchor="middle">₦40k target</text>')
    out.append("</svg>")
    return (f'<div class="math"><div class="math-head"><span class="kicker">The ₦40k math</span>'
            f'<span class="math-note">{html.escape(note)}</span></div>{"".join(out)}</div>')


def glance_card(d):
    label, start, first, diff, best, mode = d[:6]
    dots = "".join(f'<i class="{"on" if i < diff else ""}"></i>' for i in range(5))
    return f"""<div class="glance">
<div class="glance-title">At a glance</div>
<div class="glance-grid">
<div><span>Startup cost</span><b>{start}</b></div>
<div><span>First money</span><b>{first}</b></div>
<div><span>Difficulty</span><b class="dots">{dots}</b></div>
<div><span>Works</span><b>{mode}</b></div>
<div class="wide"><span>Best for</span><b>{best}</b></div>
</div></div>"""


MD = markdown.Markdown(extensions=["tables", "md_in_html", "attr_list", "sane_lists"])


def render_md(text):
    MD.reset()
    out = MD.convert(text)
    out = re.sub(r"<li>\[ \]\s*", '<li class="check">', out)
    out = re.sub(r"<ul>\s*<li class=\"check\">", '<ul class="checklist"><li class="check">', out)
    return out


def chapter_html(path, idx):
    key = path.stem
    raw = path.read_text()
    title_line, body = raw.split("\n", 1)
    title = title_line.lstrip("# ").strip()
    d = HUSTLES.get(key)
    if d:
        kicker = f"Hustle {idx:02d} · {d[0]}"
        body = body.replace("{{glance}}", glance_card(d)).replace("{{math}}", math_chart(d[6], d[7]))
    else:
        kicker = SPECIAL_KICKER.get(key, "")
    art = ILLUSTRATIONS[key]()
    return key, title, kicker, f"""<section class="chapter" id="{key}">
<div class="opener"><div class="kicker">{kicker}</div><h1>{html.escape(title)}</h1>
<div class="marker">§{key}§</div>{art}</div>
{render_md(body)}
</section>"""


def worksheets():
    weeks = "".join(f"<tr><td>{i}</td><td></td><td></td><td></td><td></td></tr>" for i in range(1, 13))
    names = "".join(f"<li>{i}. ____________________________</li>" for i in range(1, 11))
    return f"""<section class="chapter worksheet" id="ws">
<div class="opener small"><div class="kicker">Worksheet</div><h1>My 2027 Money Map</h1><div class="marker">§ws§</div></div>
<p class="lead">Fill this in with a pen. Your plan on paper is worth ten plans in your head.</p>
<div class="field"><span>My hustle for 2027</span><div class="line"></div></div>
<div class="field"><span>Why I chose it</span><div class="line"></div><div class="line"></div></div>
<div class="field-row">
<div class="field"><span>My startup budget</span><div class="line">₦</div></div>
<div class="field"><span>Start date</span><div class="line"></div></div></div>
<div class="formula ws"><b>Profit per sale</b> ₦_______ × <b>Sales per week</b> _______ = <b>₦40,000</b></div>
<div class="field"><span>Where my first customers are</span><div class="line"></div><div class="line"></div></div>
<h2>My first 10 customers</h2>
<ol class="names">{names}</ol>
<h2>12-week tracker</h2>
<table class="tracker"><thead><tr><th>Week</th><th>Sales ₦</th><th>Costs ₦</th><th>Profit ₦</th><th>Saved ₦</th></tr></thead>
<tbody>{weeks}</tbody></table>
</section>
<section class="chapter vision" id="vision">
<div class="vision-card">
<div class="kicker light">My 2027 Vision</div>
<h1>2027 must better.<br/>And I'm making it better.</h1>
<div class="vfield"><span>This year I will earn</span><div class="vline">₦</div></div>
<div class="vfield"><span>From my hustle</span><div class="vline"></div></div>
<div class="vfield"><span>I'm saving towards</span><div class="vline"></div></div>
<div class="vfield"><span>Three habits I'm keeping</span><div class="vline"></div><div class="vline"></div><div class="vline"></div></div>
<div class="vfoot">Snap this page and post it on your WhatsApp Status 📸 · #2027MoneyMap</div>
</div><div class="marker">§vision§</div>
</section>"""


CSS = (ROOT / "style.css").read_text()


def page(body, extra_class=""):
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{TITLE}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700;9..144,900&display=swap" rel="stylesheet">
<style>{CSS}</style>{"<style>@page { margin: 0; }</style>" if extra_class == "cover-body" else ""}</head><body class="{extra_class}">{body}</body></html>"""


def cover_html():
    author = f'<div class="cover-author">{html.escape(AUTHOR)}</div>' if AUTHOR else ""
    return page(f"""<div class="cover">
<div class="cover-top"><div class="cover-tag">The 2027 Edition</div>
<h1 class="cover-title">The <span>2027</span><br/>Money Map</h1>
<div class="cover-sub">15 real side hustles that can make you <b>₦40k every week</b></div></div>
<div class="cover-art-wrap">{cover_art()}</div>
<div class="cover-bottom"><div class="cover-pill">Costs · Step-by-step plans · The ₦40k math · Worksheets</div>{author}</div>
</div>""", "cover-body")


def front_matter(toc_entries):
    toc_rows = "".join(
        f'<li class="{cls}"><span class="t"><i>{html.escape(kick)}</i><b>{html.escape(t)}</b></span><span class="dots"></span><span class="p">{p}</span></li>'
        for cls, kick, t, p in toc_entries)
    year_line = f"© 2027 {html.escape(AUTHOR)}. All rights reserved." if AUTHOR else "© 2027. All rights reserved."
    return f"""
<section class="titlepage"><div class="tp-kicker">The 2027 Edition</div><h1>{TITLE}</h1><p>{SUBTITLE}</p>
{('<div class="tp-author">' + html.escape(AUTHOR) + '</div>') if AUTHOR else ''}</section>
<section class="legal">
<p><b>{TITLE}</b><br/>{SUBTITLE}</p>
<p>{year_line} No part of this book may be copied, shared, resold or distributed without written permission.</p>
<p><b>Earnings disclaimer.</b> This book shares ideas, examples and estimates for educational purposes. It does not promise or guarantee any income. Your results depend on your effort, skill, location, capital, market conditions and many other factors. Prices and figures were estimated at the time of writing and change often. Always check current prices in your area before you spend money.</p>
<p><b>Stories and names.</b> The people and scenarios used as examples in this book are illustrative and do not describe specific real individuals.</p>
<p><b>Not financial or legal advice.</b> Where a business needs registration, permits or licences (for example NAFDAC, CAC or local government permits), follow the current rules in your state.</p>
</section>
<section class="toc"><h1>What's inside</h1><ul>{toc_rows}</ul></section>"""


def render(html_str, path, footer=True):
    src = Path(str(path) + ".html")
    src.write_text(html_str)
    subprocess.run(["node", str(ROOT / "render.js"), str(src.resolve()), str(Path(path).resolve()),
                    "1" if footer else "0", TITLE], check=True)
    src.unlink()


def find_pages(pdf_path, keys, offset):
    reader = PdfReader(str(pdf_path))
    found = {}
    for i, p in enumerate(reader.pages):
        text = p.extract_text() or ""
        for k in keys:
            if k not in found and f"§{k}§" in text:
                found[k] = i + 1 + offset
    return found


def main():
    files = sorted(CONTENT.glob("*.md"))
    chapters = []
    hustle_idx = 0
    for f in files:
        idx = 0
        if f.stem in HUSTLES:
            hustle_idx += 1
            idx = hustle_idx
        chapters.append(chapter_html(f, idx))
    body_html = "".join(c[3] for c in chapters) + worksheets()
    keys = [c[0] for c in chapters] + ["ws", "vision"]

    def toc(pages):
        rows = []
        for key, title, kicker, _ in chapters:
            cls = "h" if key in HUSTLES else "s"
            short = kicker.split(" ")[1] if key in HUSTLES else "•"
            rows.append((cls, short, title, pages.get(key, "")))
        rows.append(("s", "•", "My 2027 Money Map", pages.get("ws", "")))
        rows.append(("s", "•", "My 2027 Vision Page", pages.get("vision", "")))
        return rows

    if True:
        render(cover_html(), OUT / "_cover.pdf", footer=False)
        tmp = OUT / "_body.pdf"
        render(page(front_matter(toc({})) + body_html), tmp)
        pages = find_pages(tmp, keys, offset=0)  # match the printed footer numbers
        render(page(front_matter(toc(pages)) + body_html), tmp)
        pages2 = find_pages(tmp, keys, offset=0)
        # final pass: same layout (markers take no space), markers removed
        clean = re.sub(r'<div class="marker">.*?</div>', "", body_html)
        render(page(front_matter(toc(pages2)) + clean), tmp)

    writer = PdfWriter()
    for part in (OUT / "_cover.pdf", tmp):
        for p in PdfReader(str(part)).pages:
            writer.add_page(p)
    writer.add_metadata({"/Title": f"{TITLE}: {SUBTITLE}", "/Author": AUTHOR or TITLE})
    final = OUT / "The-2027-Money-Map.pdf"
    with open(final, "wb") as fh:
        writer.write(fh)
    (OUT / "_cover.pdf").unlink()
    tmp.unlink()
    print("wrote", final, len(PdfReader(str(final)).pages), "pages")


if __name__ == "__main__":
    main()
