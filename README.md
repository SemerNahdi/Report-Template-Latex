<div align="center">
  <img src="Figures/banner.png" alt="PoliMi-IPLeiria Thesis Banner" width="800">

# Politecnico di Milano — IPLeiria Thesis Template

**A Professional LaTeX Framework for PhD Dissertations**

[![License: MIT](https://img.shields.io/badge/License-MIT-gray.svg)](https://opensource.org/licenses/MIT)
[![LaTeX](https://img.shields.io/badge/LaTeX-Project-black.svg)](https://www.latex-project.org/)
[![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-blue.svg)](https://github.com/joseareia/ipleiria-thesis/graphs/commit-activity)

[Report a Bug](https://github.com/yourusername/reponame/issues) · [Request a Feature](https://github.com/yourusername/reponame/issues) · [Ask a Question](https://github.com/yourusername/reponame/issues)

</div>

---

## Introduction

This repository provides a high-fidelity LaTeX template for PhD Thesis submissions at **Politecnico di Milano (PoliMi)**. By merging the official requirements of the **DEIB School** with the modularity and sleek design of the **IPLeiria** template, we offer a solution that is both academically rigorous and visually refined.

Whether you are just starting your doctoral journey or preparing for your final defense, this template ensures your document looks professional, stays organized, and compiles flawlessly.

## Features

- **Design Aesthetics**: Bespoke cover and back pages inspired by modern academic publications.
- **Hybrid Architecture**: Modular file structure that separates content (Chapters) from logic (Configurations).
- **Optimized Workflow**:
  - Full **XeLaTeX** support for modern typography.
  - Automated **Glossary** and **Acronym** indexing.
  - Robust **BibLaTeX** configuration for complex bibliographies.
- **Academic Integrity**: Includes built-in pages for **AI Use Declarations** and copyright management.
- **Developer-Ready**: Pre-configured `.gitignore` and clear directory hierarchy.

---

## Project Structure

```bash
Thesis/
  📂 Chapters/
    # Main thesis content (00-Intro, 01-Chapter, etc.)
  📂 Configurations/
    # Modular package settings (.sty files)
  📂 Figures/
     # Image assets and diagrams
  📂 Matter/
    # Standard pages (Abstract, Acknowledgments, Frontispieces)
  📂 Metadata/
    # Global variables, glossary definitions, and acronyms
  📂 Bibliography/       # LaTeX bibliography files (.bib)
  📄 Thesis.tex          # The main entry point for compilation
  📄 PoliMi3i_thesis.cls # Custom LaTeX document class
```

---

## Getting Started

### 1. Prerequisites

Ensure you have a modern LaTeX distribution installed:

- **Windows**: [MiKTeX](https://miktex.org/) or [TeX Live](https://www.tug.org/texlive/)
- **MacOS**: [MacTeX](https://www.tug.org/mactex/)
- **Linux**: [TeX Live](https://www.tug.org/texlive/)

### 2. Compilation

For the best results, use the **XeLaTeX** engine. If you are using `latexmk`, simply run:

```bash
latexmk -xelatex Thesis.tex
```

### 3. Customization

1. Update your thesis details in `Metadata/Metadata.tex`.
2. Edit your acronyms and glossary in `Metadata/Glossary.tex`.
3. Start writing in `Chapters/`.

---

## Acknowledgments & Credits

This template is a hybrid derivative work, standing on the shoulders of giants. We would like to express our gratitude to the original authors for their incredible work:

- **[joseareia/ipleiria-thesis](https://github.com/joseareia/ipleiria-thesis)** — For the exceptional modular architecture and premium aesthetic design.
- **[VictuarVi/PoliMi-PhD-Thesis](https://github.com/VictuarVi/PoliMi-PhD-Thesis)** — For the official Politecnico di Milano branding and structural requirements.

If you find this template useful, please consider starring the original repositories to show your support.

---

## License

Distributed under the **MIT License**. See `LICENSE` for more information.

<div align="center">
  Built for the Academic Community
</div>
