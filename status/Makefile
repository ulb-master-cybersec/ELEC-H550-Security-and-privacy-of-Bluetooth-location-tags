LATEXMK ?= latexmk
.DEFAULT_GOAL := pdf

.PHONY: pdf watch clean

pdf:
	$(LATEXMK) project_status.tex

watch:
	$(LATEXMK) -pvc -view=none project_status.tex

clean:
	$(LATEXMK) -C project_status.tex
