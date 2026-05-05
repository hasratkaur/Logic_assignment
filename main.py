import time
import csv
from parser import parse_formula
from prover import Prover, Sequent


def run_dataset(path, writer):
    total = 0
    solved = 0
    start_time = time.time()

    with open(path, "r") as file:
        for line in file:
            formula_text = line.strip()
            if not formula_text:
                continue

            total += 1

            formula = parse_formula(formula_text)
            sequent = Sequent([], [formula])

            prover = Prover()
            result = prover.prove(sequent)

            if result:
                solved += 1

            writer.writerow([path, formula_text, result])

    end_time = time.time()

    return total, solved, round(end_time - start_time, 4)


with open("results.csv", "w", newline="") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(["Dataset", "Formula", "Result"])

    datasets = ["datasets/easy.txt", "datasets/medium.txt", "datasets/hard.txt"]

    for d in datasets:
        total, solved, time_taken = run_dataset(d, writer)

        print("\nDATASET:", d)
        print("Total:", total)
        print("Solved:", solved)
        print("Time:", time_taken, "seconds")