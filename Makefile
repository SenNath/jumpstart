PYTHON ?= python3
RUN = PYTHONPATH=src $(PYTHON) -m jumpstart

.PHONY: bootstrap doctor dashboard spec-author factory-report check scenarios test audit release-check

bootstrap:
	$(RUN) init

doctor:
	$(RUN) doctor

dashboard:
	$(RUN) dashboard

spec-author:
	$(RUN) spec-author

factory-report:
	$(RUN) factory-report

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

scenarios:
	$(RUN) validate-scenarios

audit:
	$(RUN) audit

check: test scenarios audit
	$(RUN) validate-state
	$(RUN) check-dashboard

release-check: check
	$(RUN) release-check
