"""Render a .md (with $$math$$ / $math$) to PDF via headless Chrome + marked + KaTeX (CDN, needs internet).
Usage: python3 learning/topdf.py learning/lessons/00-foundations.md   -> learning/pdf/lesson-00-foundations.pdf
       python3 learning/topdf.py ROADMAP.md docs/ROADMAP.pdf           -> explicit output path
"""
import subprocess
import sys
import tempfile
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HTML = r"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/marked@12/marked.min.js"></script>
<style>
 body{font:15px/1.6 -apple-system,Helvetica,Arial,sans-serif;max-width:780px;margin:30px auto;color:#222}
 h1{border-bottom:2px solid #333;padding-bottom:6px} h2{margin-top:28px;border-bottom:1px solid #ddd}
 code{background:#f3f3f3;padding:1px 4px;border-radius:3px;font-size:13px}
 pre{background:#f6f6f6;padding:12px;border-radius:6px;white-space:pre-wrap;font-size:12px;page-break-inside:avoid}
 pre code{background:none;padding:0}
 table{border-collapse:collapse;margin:12px 0;font-size:13px} th,td{border:1px solid #ccc;padding:6px 8px;vertical-align:top}
 th{background:#f0f0f0} blockquote{border-left:4px solid #ccc;margin:0;padding:4px 14px;color:#555}
 .katex-display{margin:16px 0;overflow-x:auto;overflow-y:hidden}
</style></head><body><div id="out"></div>
<script type="text/markdown" id="md">__MD__</script>
<script>
 let src = document.getElementById('md').textContent, math = [], code = [];
 // shield code first (it may contain $), then pull math out so marked doesn't eat backslashes/underscores
 src = src.replace(/```[\s\S]*?```|`[^`\n]+`/g, m => (code.push(m), `@@C${code.length-1}@@`))
          .replace(/\$\$([\s\S]+?)\$\$/g, (_, m) => (math.push([m, true]), `@@M${math.length-1}@@`))
          .replace(/\$([^$\n]+?)\$/g, (_, m) => (math.push([m, false]), `@@M${math.length-1}@@`))
          .replace(/@@C(\d+)@@/g, (_, i) => code[i]);
 document.getElementById('out').innerHTML = marked.parse(src).replace(/@@M(\d+)@@/g, (_, i) =>
   katex.renderToString(math[i][0], {displayMode: math[i][1], throwOnError: false}));
</script></body></html>"""


def main(md_path: str, out_path: str | None = None) -> None:
    md = Path(md_path)
    # lesson-00-x.pdf / assessment-00-x.pdf so same-named files don't collide
    out = Path(out_path) if out_path else md.parent.parent / "pdf" / f"{md.parent.name.rstrip('s')}-{md.stem}.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
        f.write(HTML.replace("__MD__", md.read_text()))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--virtual-time-budget=15000", f"--print-to-pdf={out.resolve()}", f"file://{f.name}"],
                   check=True, capture_output=True)
    Path(f.name).unlink()
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
