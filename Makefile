.PHONY: test eval

test:
	python3 -m unittest discover -s tests -v

eval:
	python3 -m latent eval --dataset eval/seed_v1.jsonl
