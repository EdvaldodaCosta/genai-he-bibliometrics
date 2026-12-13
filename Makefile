.PHONY: all test site clean
all:
	bash run_all.sh
test:
	python tests/check_reference_values.py
site: all
	quarto render
clean:
	rm -rf data/processed/* results/figures/* results/tables/* docs
