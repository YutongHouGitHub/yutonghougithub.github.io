"""Build the three LaTeX documents with TeX Live, inside temporary directories."""
import concurrent.futures
import html
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = {"Home": "index.html", "Education": "education.html", "Research": "research.html"}
# Keep links from the earlier site working after the section headings were renamed.
ANCHORS = {"professional-membership": "academic", "honors-and-awards": "awards",
           "project": "experience", "publication": "publications"}


def convert(name, template):
    with tempfile.TemporaryDirectory(prefix="homepage-tex-") as directory:
        work = Path(directory)
        shutil.copy(ROOT / (name + ".tex"), work)
        shutil.copytree(ROOT / "static" / "assets", work / "static" / "assets")
        result = subprocess.run(["make4ht", "-x", "-u", "-f", "html5", name + ".tex", "mathml"],
                                cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError(name + ".tex\n" + result.stdout.decode(errors="replace"))
        rendered = (work / (name + ".html")).read_text(encoding="utf-8")
    body = re.search(r"<body[^>]*>(.*?)</body>", rendered, re.S).group(1).strip()
    body = re.sub(r"<!-- l\. \d+ -->", "", body)
    body = re.sub(r"<(/?)h([34])\b", lambda m: "<" + m[1] + "h" + str(int(m[2])-1), body)
    for old, new in ANCHORS.items():
        body = body.replace("id='" + old + "'", "id='" + new + "'")
        body = body.replace("href='#" + old + "'", "href='#" + new + "'")
    # TeX4ht emits these font switches as spans. Use the template's native text styles.
    body = re.sub(r"<span class='(?:(?:ec|cm)ti|ec-lmri)-[^']+'>(.*?)</span>", r"<em>\1</em>", body, flags=re.S)
    body = re.sub(r"<span class='(?:(?:ec|cm)bx|ec-lmbx)-[^']+'>(.*?)</span>", r"<strong>\1</strong>", body, flags=re.S)
    title = name + " | Yutong HOU"
    if name == "Home":
        heading = re.search(r"<h2\b[^>]*>(.*?)</h2>", body, re.S)
        title = re.sub("<[^>]+>", "", heading[1]).strip()
        body = body[:heading.start()] + '<div id="toptitle"><h1>' + heading[1] + '</h1></div>' + body[heading.end():]
        # Display the portrait beside the introductory paragraphs, as on the original page.
        portrait = re.search(r"<img\b[^>]*>", body)
        if portrait:
            pic = re.sub(r"alt='[^']*'", lambda _: "alt='" + html.escape(html.unescape(title), quote=True) + "'", portrait[0])
            start = body.rfind("<p", 0, portrait.start())
            intro, sep, rest = body[portrait.end():].partition("<h2")
            intro = re.sub(r"^\s*</p>", "", intro)
            if not intro.lstrip().startswith("<p"):
                intro = "<p>" + intro
            body = (body[:start] + '<table class="imgtable" role="presentation"><tr><td>' + pic +
                    '</td><td>' + intro + '</td></tr></table>' + sep + rest)
    links = []
    for label, url in PAGES.items():
        active = ' class="current" aria-current="page"' if label == name else ''
        links.append(f'<div class="menu-item"><a href="{url}"{active}>{label}</a></div>')
    slots = {"TITLE": title, "SOURCE": name+".tex", "PAGE": name.lower(), "BODY": body,
             "MENU": "\n".join(links), "HOME_SCRIPT": '<script src="static/js/scripts.js"></script>' if name == "Home" else ""}
    return re.sub(r"@([A-Z_]+)@", lambda m: slots[m[1]], template)


if __name__ == "__main__":
    template = (ROOT / "tools/page.html").read_text(encoding="utf-8")
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {name: pool.submit(convert, name, template) for name in PAGES}
        outputs = {name: job.result() for name, job in jobs.items()}
    for name, page in outputs.items():
        (ROOT / PAGES[name]).write_text(page, encoding="utf-8")
    print("Home, Education and Research updated.")
