"""A small Markdown reader for the documents the packages write: headings, paragraphs, tables, lists, quotes, rules,
code spans, bold, italics and links. Every piece of text is escaped; raw HTML in a document is shown as text."""

from __future__ import annotations

import html
import re

_INLINE = re.compile(r"(`[^`]+`)|(\*\*[^*]+\*\*)|(\[[^\]]+\]\([^)\s]+\))|(\*[^*\s][^*]*\*)")


def inline(text: str) -> str:
    out, pos = [], 0
    for m in _INLINE.finditer(text):
        out.append(html.escape(text[pos:m.start()], quote=False))
        token = m.group(0)
        if token.startswith("`"):
            out.append(f"<code>{html.escape(token[1:-1], quote=False)}</code>")
        elif token.startswith("**"):
            out.append(f"<strong>{inline(token[2:-2])}</strong>")
        elif token.startswith("["):
            label, url = token[1:-1].split("](", 1)
            if url.startswith(("http://", "https://")):
                out.append(f'<a href="{html.escape(url)}" rel="noreferrer">{html.escape(label, quote=False)}</a>')
            else:  # a link to a neighbouring file has no target in the browser
                out.append(html.escape(label, quote=False))
        else:
            out.append(f"<em>{inline(token[1:-1])}</em>")
        pos = m.end()
    out.append(html.escape(text[pos:], quote=False))
    return "".join(out)


def _cells(line: str) -> list[str]:
    body = line.strip()
    body = body[1:] if body.startswith("|") else body
    body = body[:-1] if body.endswith("|") and not body.endswith("\\|") else body
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", body)]


def to_html(text: str, heading_shift: int = 1) -> str:
    """Render Markdown as HTML. ``heading_shift`` lowers every heading, so that a document's title sits under the page title."""
    lines = text.splitlines()
    out: list[str] = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
        elif stripped.startswith("```"):
            block = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            out.append("<pre>" + html.escape("\n".join(block), quote=False) + "</pre>")
        elif re.match(r"#{1,6} ", stripped):
            level = min(6, len(stripped) - len(stripped.lstrip("#")) + heading_shift)
            out.append(f"<h{level}>{inline(stripped.lstrip('#').strip())}</h{level}>")
            i += 1
        elif stripped in ("---", "***", "___"):
            out.append("<hr>")
            i += 1
        elif stripped.startswith("|") and i + 1 < n and re.match(r"\s*\|?\s*:?-{3,}", lines[i + 1]):
            head = _cells(stripped)
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(_cells(lines[i]))
                i += 1
            out.append('<div class="tablewrap"><table class="doc"><thead><tr>' + "".join(f'<th scope="col">{inline(c)}</th>' for c in head) + "</tr></thead><tbody>")
            out += ["<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>" for row in rows]
            out.append("</tbody></table></div>")
        elif stripped.startswith(">"):
            block = []
            while i < n and lines[i].strip().startswith(">"):
                block.append(lines[i].strip()[1:].strip())
                i += 1
            out.append(f"<blockquote>{inline(' '.join(block))}</blockquote>")
        elif re.match(r"([-*]|\d+\.) ", stripped):
            ordered = stripped[0].isdigit()
            items = []
            while i < n and (re.match(r"\s*([-*]|\d+\.) ", lines[i]) or (lines[i].startswith("  ") and lines[i].strip())):
                if re.match(r"\s*([-*]|\d+\.) ", lines[i]):
                    items.append(re.sub(r"^\s*([-*]|\d+\.) ", "", lines[i]))
                else:
                    items[-1] += " " + lines[i].strip()
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(item)}</li>" for item in items) + f"</{tag}>")
        else:
            block = []
            while i < n and lines[i].strip() and not re.match(r"(#{1,6} |\||>|```|([-*]|\d+\.) )", lines[i].strip()) and lines[i].strip() not in ("---", "***"):
                block.append(lines[i].strip())
                i += 1
            if not block:   # a line that starts like a block but is none
                block, i = [stripped], i + 1
            out.append(f"<p>{inline(' '.join(block))}</p>")
    return "\n".join(out)
