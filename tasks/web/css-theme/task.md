`styles.css` hard-codes its colors everywhere. Introduce a theme:

1. Define CSS custom properties in `:root`: `--bg`, `--text`, `--primary`, `--muted`, `--border` with the current light-mode values.
2. Replace **every** hard-coded color in the rules with `var(--...)`. After this, color values (hex, rgb(), named colors like `white`) may appear only inside `:root` blocks.
3. Add dark mode with `@media (prefers-color-scheme: dark)` that redefines all five variables on `:root` (dark background, light text — your choice of values).
4. Don't change anything else (sizes, spacing, selectors).

Current colors: background `#ffffff`, text `#1f2328`, primary `#0969da`, muted `#656d76`, border `#d0d7de`. (`white` is the same as the background.)
