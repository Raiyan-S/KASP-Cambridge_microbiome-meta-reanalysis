# KAUST Academy Technical Report Template

A modern LaTeX report template for KAUST Academy projects, styled after the
technical reports of leading AI labs and built on the official KAUST /
KAUST Academy color palette.

## Quick start

1. **Overleaf**: upload this folder as a new project (or zip it and use
   *New Project → Upload Project*). Set the compiler to **pdfLaTeX**
   (Menu → Compiler). Biber is used automatically for the bibliography.
2. Edit the metadata block at the top of `main.tex`: title, subtitle,
   program line, students, mentor, date, correspondence, code repository,
   and project page.
3. Write your abstract in `sections/abstract.tex` (plain text only — it is
   typeset inside the rounded box on the cover).
4. Fill in the section files under `sections/`.
5. Add references to `bibliography.bib` and cite them with `\cite{...}`.

## What's included

| File | Purpose |
| --- | --- |
| `kaustacademy.cls` | The document class: branding, cover, boxes, colors |
| `main.tex` | Metadata + document skeleton — this is what you edit first |
| `sections/*.tex` | One file per report section |
| `bibliography.bib` | BibTeX database |
| `logos/` | KAUST Academy and KAUST logos |

## Template features

- **Branded cover page** — logo band, multicolor "prism rule", title block,
  author list with emails, rounded abstract box, and `Date / Correspondence /
  Code / Project Page` metadata lines with icons.
- **Brand colors** available everywhere: `kanavy`, `kateal`, `kagold`,
  `kaorange`, `kalime`, `kagray` (e.g. `\textcolor{kateal}{...}`).
- **Callout boxes**: `insight`, `takeaway`, `kanote`, `kaalert`, and the
  generic `\begin{kabox}[<color>]{<title>} ... \end{kabox}`.
- **Styled code listings** via `lstlisting` (Python and many other languages).
- **Modern typography** — Palatino-family body (`newpx`) with Source Sans
  Pro headings, `booktabs` tables, styled captions, lists, and TOC.

See the *Template Features* and *LaTeX Quick Reference* sections in the
compiled PDF for copy-paste examples.

## Notes

- The old `report.cls` is kept only for backward compatibility with
  previous reports; new reports should use `\documentclass{kaustacademy}`
  (already set in `main.tex`).
- This template is a personal initiative and is not officially provided by
  KAUST Academy.
