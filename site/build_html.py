"""Build a self-contained HTML version of the paper for GitHub Pages.

Reads paper/main.md, converts to HTML (with MathJax for math), copies the
figure, and writes _site/paper.html.

Usage:
    python site/build_html.py --in paper/main.md --out _site/paper.html
"""

from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

import markdown

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
           Helvetica, Arial, sans-serif;
           max-width: 820px; margin: 2.5rem auto; padding: 0 1.5rem;
           color: #1a1a1a; line-height: 1.7; font-size: 1rem; }}
    h1 {{ font-size: 1.75rem; line-height: 1.3; margin-bottom: 0.2rem; }}
    h2 {{ font-size: 1.3rem; border-bottom: 2px solid #eaecef;
          padding-bottom: 0.25rem; margin-top: 2.2rem; }}
    h3 {{ font-size: 1.1rem; margin-top: 1.6rem; }}
    .authors {{ color: #444; font-size: 1rem; }}
    .status {{ display: inline-block; background: #f0f0f0; border: 1px solid #ddd;
              border-radius: 999px; padding: 0.2rem 0.8rem; font-size: 0.85rem;
              color: #555; }}
    blockquote {{ border-left: 4px solid #d0d7de; margin: 1rem 0;
                  padding: 0.2rem 1rem; color: #444; background: #fafbfc; }}
    code {{ background: #f0f0f0; border-radius: 4px; padding: 0.1rem 0.35rem;
            font-size: 0.9em; }}
    pre {{ background: #f6f8fa; border-radius: 6px; padding: 0.9rem; overflow-x: auto; }}
    pre code {{ background: none; padding: 0; }}
    table {{ border-collapse: collapse; margin: 1rem 0; width: 100%; }}
    th, td {{ border: 1px solid #d0d7de; padding: 0.45rem 0.7rem; text-align: left; }}
    th {{ background: #f6f8fa; }}
    img {{ max-width: 100%; height: auto; border: 1px solid #e1e4e8; border-radius: 6px; }}
    a {{ color: #0969da; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .back {{ font-size: 0.9rem; margin-bottom: 1.5rem; }}
    footer {{ margin-top: 3rem; color: #888; font-size: 0.85rem;
              border-top: 1px solid #eee; padding-top: 1rem; }}
  </style>
  <script>
    window.MathJax = {{
      tex: {{ inlineMath: [['$', '$']],
             displayMath: [['$$', '$$']],
             packages: {{'[+]': ['base']}} }},
      svg: {{ fontCache: 'global' }},
      options: {{ processHtmlClass: 'math' }}
    }};
  </script>
  <script async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js">
  </script>
</head>
<body>
  <p class="back"><a href="index.html">&larr; Home</a></p>
  {body}
  <footer>
    Source: <a href="https://github.com/pksw4u/self-corruption-agents">
      github.com/pksw4u/self-corruption-agents</a>
  </footer>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", default="paper/main.md")
    ap.add_argument("--out", dest="dst", default="_site/paper.html")
    ap.add_argument("--figures", dest="figures", default="paper/figures")
    args = ap.parse_args()

    src = Path(args.src)
    dst = Path(args.dst)
    md_text = src.read_text(encoding="utf-8")

    # Extract the H1 title for the <title> (strip markdown # markers).
    m = re.match(r"#\s+(.+)$", md_text, re.MULTILINE)
    title = m.group(1).strip() if m else "Self-Corruption"

    body = markdown.markdown(md_text, extensions=["tables", "fenced_code", "sane_lists"])

    html = HTML_TEMPLATE.format(title=title, body=body)

    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(html, encoding="utf-8")

    # Copy figures so image references resolve (figures/... is relative to paper/).
    fig_src = Path(args.figures)
    if fig_src.is_dir():
        fig_dst = dst.parent / "figures"
        fig_dst.mkdir(parents=True, exist_ok=True)
        for f in fig_src.glob("*"):
            if f.is_file():
                shutil.copy2(f, fig_dst / f.name)

    print(f"wrote {dst}")


if __name__ == "__main__":
    main()
