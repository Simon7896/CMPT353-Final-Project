# Makefile for LaTeX report compilation

# Variables
MAIN = main
TEXFILE = $(MAIN).tex
PDFFILE = $(MAIN).pdf
AUXFILES = $(MAIN).aux $(MAIN).log $(MAIN).bbl $(MAIN).blg $(MAIN).toc $(MAIN).out

# Default target
all: $(PDFFILE)

# Compile PDF with bibliography
$(PDFFILE): $(TEXFILE) references/bibliography.bib sections/*.tex
	@echo "Compiling LaTeX document..."
	pdflatex $(MAIN)
	bibtex $(MAIN)
	pdflatex $(MAIN)
	pdflatex $(MAIN)
	@echo "PDF compilation complete: $(PDFFILE)"

# Quick compile (no bibliography)
quick: $(TEXFILE)
	pdflatex $(MAIN)

# Clean auxiliary files
clean:
	rm -f $(AUXFILES)

# Clean all generated files including PDF
cleanall: clean
	rm -f $(PDFFILE)

# View PDF (Linux)
view: $(PDFFILE)
	xdg-open $(PDFFILE) 2>/dev/null || echo "PDF viewer not available"

# Check for required files
check:
	@echo "Checking required files..."
	@test -f $(TEXFILE) && echo "✓ Main file: $(TEXFILE)" || echo "✗ Missing: $(TEXFILE)"
	@test -f references/bibliography.bib && echo "✓ Bibliography: references/bibliography.bib" || echo "✗ Missing: references/bibliography.bib"
	@test -d sections && echo "✓ Sections directory exists" || echo "✗ Missing: sections directory"
	@test -d figures && echo "✓ Figures directory exists" || echo "✗ Missing: figures directory"
	@ls sections/*.tex >/dev/null 2>&1 && echo "✓ Section files found" || echo "✗ No section files found"

# Copy figures from main directory
copy-figures:
	@echo "Copying figures from parent directory..."
	cp ../bc_collision_analysis.png figures/ 2>/dev/null || echo "bc_collision_analysis.png not found"
	cp ../bc_correlation_analysis.png figures/ 2>/dev/null || echo "bc_correlation_analysis.png not found"
	@echo "Figures copied to figures/ directory"

# Help
help:
	@echo "Available targets:"
	@echo "  all          - Compile PDF with bibliography (default)"
	@echo "  quick        - Quick compile without bibliography"
	@echo "  clean        - Remove auxiliary files"
	@echo "  cleanall     - Remove all generated files including PDF"
	@echo "  view         - Open PDF with default viewer"
	@echo "  check        - Check for required files"
	@echo "  copy-figures - Copy figures from parent directory"
	@echo "  help         - Show this help message"

.PHONY: all quick clean cleanall view check copy-figures help
