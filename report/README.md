# LaTeX Report for BC Traffic Collision Analysis

This directory contains the LaTeX source files for the traffic collision analysis report.

## Structure

```
report/
├── main.tex              # Main document file
├── sections/             # Individual report sections
│   ├── introduction.tex  # Introduction and background
│   ├── methodology.tex   # Data and statistical methods
│   ├── results.tex       # Analysis results
│   ├── discussion.tex    # Discussion and interpretation
│   ├── conclusion.tex    # Conclusions and future work
│   └── appendix.tex      # Supplementary material
├── figures/              # Generated plots and figures
├── references/           # Bibliography and citations
│   └── bibliography.bib  # BibTeX reference file
└── README.md            # This file
```

## Compilation

To compile the PDF report:

1. Ensure LaTeX is installed (TeX Live, MikTeX, etc.)
2. Navigate to the report directory
3. Run: `pdflatex main.tex`
4. Run: `bibtex main` (for bibliography)
5. Run: `pdflatex main.tex` (twice more for cross-references)

Or use a LaTeX editor like TeXmaker, TeXstudio, or Overleaf.

## Adding Figures

1. Copy generated plots from the main analysis to the `figures/` directory
2. Reference figures in the LaTeX files using `\includegraphics{filename}`
3. The `\graphicspath{{figures/}}` command in main.tex sets the search path

## Customization

- Modify `main.tex` for document-wide settings and packages
- Edit individual section files in `sections/` for content
- Add references to `references/bibliography.bib`
- Adjust formatting and styling as needed

## Generated Figures

The analysis script generates:
- `bc_collision_analysis.png` - Collision trends and rates
- `bc_correlation_analysis.png` - Statistical correlation visualizations

Copy these to the `figures/` directory for inclusion in the report.
