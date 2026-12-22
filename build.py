"""Build the static site: wrap each page body in src/ with the shared header and footer.

Each file in src/ starts with one JSON comment line:
    <!-- {"path": "qawarden/", "title": "...", "description": "...", "nav": "products"} -->
Output goes to <path>index.html at the repo root, which GitHub Pages serves.
Run: python3 build.py
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).parent
SITE = "Research Token Labs"

LOGO = """<svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true">
<rect width="30" height="30" rx="7" fill="#12355b"/>
<path d="M8 9h9.5a4 4 0 0 1 0 8H8z" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/>
<path d="M13.5 17l5 5.5" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>
<path d="M8 17v5.5" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>
</svg>"""

NAV = [
    ("solutions", "solutions/", "Solutions"),
    ("products", "products/", "Products"),
    ("company", "company/", "Company"),
    ("security", "security/", "Security"),
    ("support", "support/", "Support"),
]


def rel(depth: int) -> str:
    return "../" * depth or "./"


def header(depth: int, current: str) -> str:
    r = rel(depth)
    here = ' aria-current="page"'
    links = "".join(
        f'<a href="{r}{href}"{here if key == current else ""}>{label}</a>'
        for key, href, label in NAV
    )
    cta = f'<a class="nav-cta" href="{r}contact/">Contact us</a>'
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="container">
    <a class="logo" href="{r}">{LOGO}<span>{SITE}</span></a>
    <nav class="nav" aria-label="Main">{links}{cta}</nav>
    <details class="menu"><summary>Menu</summary><nav aria-label="Main">{links}<a href="{r}contact/">Contact us</a></nav></details>
  </div>
</header>"""


def footer(depth: int) -> str:
    r = rel(depth)
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div>
        <a class="logo" href="{r}">{LOGO}<span>{SITE}</span></a>
        <p>Applied AI and software engineering: AI agents, automation, custom software and our own products.</p>
      </div>
      <div>
        <h3>Solutions</h3>
        <ul>
          <li><a href="{r}solutions/#agents">AI agents and automation</a></li>
          <li><a href="{r}solutions/#llm">LLM applications</a></li>
          <li><a href="{r}solutions/#software">Custom software</a></li>
          <li><a href="{r}solutions/#quality">Test automation</a></li>
        </ul>
      </div>
      <div>
        <h3>Products</h3>
        <ul>
          <li><a href="{r}audit-evidence-exporter/">Audit Evidence Exporter</a></li>
          <li><a href="{r}qawarden/">QAWarden</a></li>
          <li><a href="{r}screenshot-api/">Screenshot API</a></li>
        </ul>
      </div>
      <div>
        <h3>Company</h3>
        <ul>
          <li><a href="{r}company/">About</a></li>
          <li><a href="{r}contact/">Contact</a></li>
          <li><a href="mailto:hello@researchtokenlabs.com">hello@researchtokenlabs.com</a></li>
          <li><a href="{r}security/">Security</a></li>
          <li><a href="{r}privacy/">Privacy</a></li>
          <li><a href="{r}support/">Support</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-base">
      <span>&copy; 2026 Research Token Labs</span>
      <span>This site uses no cookies or analytics.</span>
    </div>
  </div>
</footer>"""


FAVICON = (
    "data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 30 30'>"
    "<rect width='30' height='30' rx='7' fill='%2312355b'/>"
    "<path d='M8 9h9.5a4 4 0 0 1 0 8H8z' fill='none' stroke='white' stroke-width='2.4'/>"
    "<path d='M13.5 17l5 5.5M8 17v5.5' stroke='white' stroke-width='2.4' stroke-linecap='round'/></svg>"
)


def build() -> None:
    for src in sorted((ROOT / "src").glob("*.html")):
        text = src.read_text()
        meta_line, body = text.split("\n", 1)
        meta = json.loads(re.match(r"<!--\s*(\{.*\})\s*-->", meta_line).group(1))
        path = meta["path"]
        depth = path.count("/")
        r = rel(depth)
        body = body.replace("{{root}}", r)
        title = meta["title"] if path == "" else f'{meta["title"]} | {SITE}'
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>if(location.protocol==="http:"&&/(^|\.)researchtokenlabs\.com$/.test(location.hostname))location.replace("https://researchtokenlabs.com"+location.pathname+location.search+location.hash)</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{meta["description"]}">
<link rel="canonical" href="https://researchtokenlabs.com/{path}">
<link rel="icon" href="{FAVICON}">
<link rel="stylesheet" href="{r}assets/site.css">
</head>
<body>
{header(depth, meta.get("nav", ""))}
<main id="main">
{body.strip()}
</main>
{footer(depth)}
</body>
</html>
"""
        out = ROOT / path / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html)
        print("built", out.relative_to(ROOT))


if __name__ == "__main__":
    build()
