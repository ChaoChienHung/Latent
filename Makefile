.PHONY: test eval

RUN ?= main

test:
	python3 -m unittest discover -s app/tests
	python3 -m unittest discover -s experiments -t experiments

# After changing code or the pipeline, name a new run: make eval RUN=<name>
eval:
	cd experiments && python3 -m Pipeline.run Analyze app seed_v1 --run $(RUN)
