.PHONY: test validate card

test:
	python3 -m unittest discover -s tests -v

validate:
	python3 tools/validate.py

card:
	python3 pipeline/make_dataset_card.py
