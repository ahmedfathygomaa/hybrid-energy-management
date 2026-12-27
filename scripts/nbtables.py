"""Read the HTML tables stored in a notebook's outputs (standard library only)."""
import json
from html.parser import HTMLParser


class _Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables, self.cell, self.skip = [], None, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "style":
            self.skip = True
        elif tag == "table":
            self.tables.append({"head": [], "body": [], "part": "body"})
        elif tag in ("thead", "tbody"):
            self.tables[-1]["part"] = "head" if tag == "thead" else "body"
        elif tag == "tr":
            self.tables[-1][self.tables[-1]["part"]].append([])
        elif tag in ("td", "th"):
            self.cell = {"text": "", "rows": int(a.get("rowspan") or 1), "cols": int(a.get("colspan") or 1)}

    def handle_endtag(self, tag):
        if tag == "style":
            self.skip = False
        elif tag in ("td", "th") and self.cell is not None:
            self.cell["text"] = " ".join(self.cell["text"].split())
            self.tables[-1][self.tables[-1]["part"]][-1].append(self.cell)
            self.cell = None

    def handle_data(self, data):
        if self.cell is not None and not self.skip:
            self.cell["text"] += data


def _expand(rows):
    grid = {}
    for r, row in enumerate(rows):
        c = 0
        for cell in row:
            while (r, c) in grid:
                c += 1
            for i in range(cell["rows"]):
                for j in range(cell["cols"]):
                    grid[r + i, c + j] = cell["text"]
            c += cell["cols"]
    n = 1 + max((k[1] for k in grid), default=-1)
    return [[grid.get((r, c), "") for c in range(n)] for r in range(len(rows))]


def cell_tables(notebook, cell_id):
    """All tables printed by one code cell, as {'head': rows, 'body': rows}."""
    cell = next(c for c in notebook["cells"] if c.get("id") == cell_id)
    out = []
    for o in cell.get("outputs", []):
        html = o.get("data", {}).get("text/html")
        if html:
            p = _Tables()
            p.feed("".join(html))
            out += [{"head": _expand(t["head"]), "body": _expand(t["body"])} for t in p.tables]
    return out


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
