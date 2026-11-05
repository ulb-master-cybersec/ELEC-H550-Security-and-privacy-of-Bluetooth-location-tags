LATEXMK ?= latexmk
.DEFAULT_GOAL := pdf

.PHONY: pdf watch clean

pdf:
	$(LATEXMK) main.tex

watch:
	$(LATEXMK) -pvc -view=none main.tex

clean:
	$(LATEXMK) -C main.tex
