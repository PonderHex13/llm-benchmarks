An accessibility audit of `index.html` found these issues. Fix all of them without changing what the page shows:

1. The page language is not set (it is English).
2. Images have no text alternative. The logo should be announced as "Acme Books"; the decorative divider image should be ignored by screen readers (empty alt).
3. Form fields have no labels. Every `input`, `select` and `textarea` needs a `<label for=...>` connected to its `id`.
4. "Buttons" built from `div`s with `onclick` must become real `<button type="button">` elements (keep their onclick and text).
5. Heading levels skip (h1 → h4). Use h2 for the section headings.
6. The "Read more" links are ambiguous. Give each a unique accessible name with `aria-label` (e.g. "Read more about Dune").
