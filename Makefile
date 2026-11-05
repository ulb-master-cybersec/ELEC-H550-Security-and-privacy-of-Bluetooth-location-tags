.DEFAULT_GOAL := help

.PHONY: help report watch clean

help:
	@printf '%s\n' 'make report  Build report/build/main.pdf' 'make watch   Rebuild on report source changes' 'make clean   Remove generated report files'

report:
	$(MAKE) -C report pdf

watch:
	$(MAKE) -C report watch

clean:
	$(MAKE) -C report clean
