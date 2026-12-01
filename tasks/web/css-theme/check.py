import re
import tinycss2
from checklib import check, done, read

css = read("styles.css") or ""
rules = tinycss2.parse_stylesheet(css, skip_whitespace=True, skip_comments=True)
COLOR = re.compile(r"#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(|\b(white|black|red|blue|gray|grey)\b", re.I)
VARS = ["--bg", "--text", "--primary", "--muted", "--border"]
LIGHT = {"--bg": "#ffffff", "--text": "#1f2328", "--primary": "#0969da", "--muted": "#656d76", "--border": "#d0d7de"}

def decls(rule):
    out = {}
    for d in tinycss2.parse_declaration_list(rule.content or [], skip_whitespace=True, skip_comments=True):
        if d.type == "declaration":
            out[d.name if d.name.startswith("--") else d.lower_name] = tinycss2.serialize(d.value).strip()
    return out

root_light, root_dark, normal = {}, {}, {}
for r in rules:
    if r.type == "qualified-rule":
        sel = tinycss2.serialize(r.prelude).strip()
        (root_light if sel == ":root" else normal.setdefault(sel, {})).update(decls(r))
    elif r.type == "at-rule" and r.lower_at_keyword == "media":
        pre = tinycss2.serialize(r.prelude).replace(" ", "").lower()
        inner = tinycss2.parse_rule_list(r.content or [], skip_whitespace=True, skip_comments=True)
        for ir in inner:
            if ir.type == "qualified-rule" and tinycss2.serialize(ir.prelude).strip() == ":root" and "prefers-color-scheme:dark" in pre:
                root_dark.update(decls(ir))

for v in VARS:
    check(root_light.get(v, "").lower() == LIGHT[v], f":root {v}: {LIGHT[v]} (got {root_light.get(v)})")
    check(v in root_dark and root_dark[v].lower() != LIGHT[v], f"dark mode redefines {v} (got {root_dark.get(v)})")
leftover = [(s, k, v) for s, d in normal.items() for k, v in d.items() if COLOR.search(v)]
check(not leftover, f"no hard-coded colors outside :root ({leftover[:4]})")
used = set(re.findall(r"var\(\s*(--[\w-]+)", css))
check(used and used <= set(VARS), f"only defined variables used ({sorted(used)})")
EXPECT = {"body": {"background": "var(--bg)", "color": "var(--text)"}, "a": {"color": "var(--primary)"},
          ".card": {"border": "1px solid var(--border)", "background": "var(--bg)"}, ".card .meta": {"color": "var(--muted)"},
          ".button": {"background": "var(--primary)", "color": "var(--bg)", "border": "1px solid var(--primary)"},
          "hr": {"border-top": "1px solid var(--border)"}}
for sel, props in EXPECT.items():
    for k, v in props.items():
        got = re.sub(r"\s+", " ", normal.get(sel, {}).get(k, ""))
        check(got == v, f"{sel} {{{k}: {v}}} (got {got!r})")
SAME = {"body": {"margin": "0", "font-family": "system-ui, sans-serif"}, ".card": {"border-radius": "6px", "padding": "16px"},
        ".card .meta": {"font-size": "0.875rem"}, ".button": {"padding": "6px 12px"}, "hr": {"border": "0"}}
ok = all(normal.get(s, {}).get(k) == v for s, p in SAME.items() for k, v in p.items())
check(ok, "non-color properties unchanged")
done()
