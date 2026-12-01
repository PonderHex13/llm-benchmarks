from html.parser import HTMLParser
from checklib import check, done, read

class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.tags = []; self.text = {}; self.stack = []
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs))); self.stack.append(len(self.tags) - 1)
    def handle_endtag(self, tag):
        if self.stack: self.stack.pop()
    def handle_data(self, data):
        for i in self.stack[-1:]:
            self.text[i] = self.text.get(i, "") + data

html = read("index.html") or ""
p = P(); p.feed(html)
T = p.tags
def all_(tag): return [(i, a) for i, (t, a) in enumerate(T) if t == tag]

check(any(a.get("lang", "").lower().startswith("en") for _, a in all_("html")), "html lang=en")
imgs = {a.get("src"): a for _, a in all_("img")}
check(imgs.get("logo.svg", {}).get("alt") == "Acme Books", "logo alt='Acme Books'")
check(imgs.get("divider.png", {}).get("alt", None) == "", "divider alt='' (decorative)")
labels = {a.get("for") for _, a in all_("label")}
for fid in ["name", "email", "topic", "note"]:
    check(fid in labels, f"label for #{fid}")
check(not [a for _, a in all_("div") if "onclick" in a], "no div with onclick")
btns = [(i, a) for i, a in all_("button")]
for txt, oc in [("Subscribe", "subscribe()"), ("Print this page", "window.print()")]:
    check(any(p.text.get(i, "").strip() == txt and a.get("type") == "button" and a.get("onclick") == oc for i, a in btns),
          f"<button type=button onclick={oc}> '{txt}'")
levels = [int(t[1]) for t, _ in T if len(t) == 2 and t[0] == "h" and t[1].isdigit()]
check(levels == [1, 2, 2], f"headings h1,h2,h2 (got {levels})")
links = all_("a")
labels_a = [a.get("aria-label", "") for _, a in links]
check(len(links) == 2 and all("dune" in labels_a[0].lower() for _ in [0]) and "neuromancer" in labels_a[1].lower(),
      f"read-more links have unique aria-labels ({labels_a})")
check("Staff picks" in html and "Newsletter" in html and "Dune" in html and 'placeholder="Your name"' in html, "content unchanged")
done()
