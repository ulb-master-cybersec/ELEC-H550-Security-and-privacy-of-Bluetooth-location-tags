.DEFAULT_GOAL := help

.PHONY: help report status watch clean

help:
	@printf '%s\n' 'make report  Build report/build/main.pdf' 'make status  Build status/build/project_status.pdf' 'make watch   Rebuild on report source changes' 'make clean   Remove generated report and status files'

report:
	$(MAKE) -C report pdf

status:
	$(MAKE) -C status pdf

watch:
	$(MAKE) -C report watch

clean:
	$(MAKE) -C report clean
	$(MAKE) -C status clean
