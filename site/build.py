"""Build the web version of the booklet into _site/. Needs: pip install markdown"""
import html
import re
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
BASE = "https://sharifpr-ir.github.io/python-numerical-project-guide/"
REPO = "https://github.com/sharifpr-ir/python-numerical-project-guide"
BOOK = "پروژه عددی با پایتون"
DESCRIPTIONS = {
    "index": "کتابچه رایگان فارسی برای دانشجویان مهندسی: حل عددی با پایتون، آزمون مرتبه دقت، پایداری، خطای شبکه و گزارش قابل دفاع، با کد کامل.",
    "01-before-coding": "پیش از نوشتن کد پایتون برای پروژه عددی: معادله و فرض‌ها، جدول ورودی با واحد، حدس جواب و مسئله‌ای که حل دقیق دارد.",
    "02-ode": "حل معادله دیفرانسیل معمولی با پایتون به روش اویلر و رانگ‌کوتای مرتبه چهار، همراه آزمون مرتبه دقت و یک خطای پنهان.",
    "03-heat": "حل معادله رسانش گرما با پایتون به روش صریح و ضمنی، شرط پایداری عدد فوریه و آزمایش تعاملی گام زمانی.",
    "04-mesh": "تخمین خطای شبکه با سه شبکه و شاخص GCI در پایتون، و اثر شرط مرزی مرتبه یک بر کل جواب.",
    "05-report": "نمودار، جدول و بخش اعتبارسنجی در گزارش پروژه عددی پایتون، با فهرست بررسی پیش از تحویل.",
    "06-debugging": "اشکال‌یابی کد عددی پایتون: جدول نشانه‌ها، علت محتمل و اولین کار برای nan، ناپایداری و مرتبه دقت پایین.",
}
LAB = """<div class="lab">
<h3>خودتان امتحان کنید</h3>
<p>لغزنده را حرکت دهید و ببینید حل از کدام گام زمانی خراب می‌شود.</p>
<label for="steps">تعداد گام در ۲۰ ثانیه (چپ: بیشتر، راست: کمتر)</label>
<input type="range" id="steps" min="70" max="200" value="100">
<output id="lab-out" for="steps"></output>
<canvas id="lab-plot" role="img" aria-label="نمودار دمای دیوار بر حسب فاصله از سطح، برای گام زمانی انتخاب‌شده"></canvas>
</div>
<script src="assets/lab.js" defer></script>"""


def to_html(text):
    text = re.sub(r"^</?div.*>$", "", text, flags=re.M)
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    body = re.sub(r'href="(?:chapters/)?(\d\d-[\w-]+)\.md"', r'href="\1.html"', body)
    body = body.replace('href="../code/', f'href="{REPO}/blob/main/code/').replace('src="../figures/', 'src="figures/')
    body = body.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
    body = re.sub(r"<li>\[ \] (.*?)</li>", r'<li><label><input type="checkbox"> <span>\1</span></label></li>', body)
    return body.replace('<ul>\n<li><label>', '<ul class="task">\n<li><label>')


def page(name, title, body, chapters):
    items = "".join(
        f'<li><a href="{n}.html"{" aria-current=page" if n == name else ""}>{html.escape(t)}</a></li>' for n, t in chapters
    )
    url = BASE + ("" if name == "index" else f"{name}.html")
    full = BOOK if name == "index" else f"{title} | {BOOK}"
    description = html.escape(DESCRIPTIONS[name])
    return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full)}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{html.escape(full)}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}figures/stability.png">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%230b6b61'/%3E%3Cpath d='M4 24l6-14 6 12 6-16 6 18' fill='none' stroke='white' stroke-width='3'/%3E%3C/svg%3E">
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<a class="skip" href="#main">رفتن به متن</a>
<div class="wrap">
<aside><nav aria-label="فصل‌ها"><a class="home" href="./">{BOOK}</a><ol>{items}</ol></nav></aside>
<main id="main">
{body}
<footer>متن با مجوز CC BY 4.0 و کد با مجوز MIT. <a href="{REPO}">کدها در گیت‌هاب</a></footer>
</main>
</div>
</body>
</html>
"""


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / "site" / "root", OUT)
    shutil.copytree(ROOT / "figures", OUT / "figures")
    shutil.copytree(ROOT / "site" / "assets", OUT / "assets")
    sources = sorted((ROOT / "chapters").glob("*.md"))
    texts = {p.stem: p.read_text(encoding="utf-8") for p in sources}
    chapters = [(n, re.search(r"^# (.+)$", t, re.M).group(1)) for n, t in texts.items()]

    for i, (name, title) in enumerate(chapters):
        text = re.sub(r"^\[(?:فصل بعد|برگشت به فهرست).*$", "", texts[name], flags=re.M)
        body = to_html(text)
        if name == "03-heat":
            body = body.replace("<h2>روش ضمنی</h2>", LAB + "\n<h2>روش ضمنی</h2>")
            assert "lab-plot" in body
        before = f'<a href="{chapters[i-1][0]}.html">فصل قبل</a>' if i else '<a href="./">فهرست</a>'
        after = f'<a href="{chapters[i+1][0]}.html">فصل بعد: {chapters[i+1][1][3:]}</a>' if i + 1 < len(chapters) else '<a href="./">بازگشت به فهرست</a>'
        body += f'\n<div class="pager">{before}{after}</div>'
        (OUT / f"{name}.html").write_text(page(name, title, body, chapters), encoding="utf-8")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    body = to_html(re.sub(r"^\*\*نسخه وب.*$", "", readme, flags=re.M))
    body = re.sub(r"<h1>(.*?)</h1>\s*<p>(.*?)</p>", r'<div class="cover"><h1>\1</h1><p>\2</p></div>', body, count=1, flags=re.S)
    (OUT / "index.html").write_text(page("index", BOOK, body, chapters), encoding="utf-8")
    urls = [BASE] + [f"{BASE}{n}.html" for n, _ in chapters]
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")

    for f in OUT.glob("*.html"):
        for link in re.findall(r'(?:href|src)="([^"#]+)"', f.read_text(encoding="utf-8")):
            if "://" not in link and not link.startswith("data:") and not (OUT / link).exists():
                raise SystemExit(f"Broken link in {f.name}: {link}")
    print(f"{len(urls)} pages written to {OUT}")


if __name__ == "__main__":
    main()
