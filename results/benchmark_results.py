import os
import csv
import numpy as np
from collections import defaultdict


def load_csv(filename):
    if not os.path.isfile(filename):
        print("Fichero " + filename + " no encontrado.")
        return
    
    rows = []
    with open(filename, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows

def print_stats(label, values):
    v = np.array(values, dtype=np.float64)
    print("    {:<30} (n={})".format(label, len(v)))
    print("      Media:   {:.3f} ms".format(np.mean(v)))
    print("      Std dev: {:.3f} ms".format(np.std(v)))
    print("      P50:     {:.3f} ms".format(np.percentile(v, 50)))
    print("      P95:     {:.3f} ms".format(np.percentile(v, 95)))
    print("      P99:     {:.3f} ms".format(np.percentile(v, 99)))

def analyze(filename):
    rows = load_csv(filename)
    
    if not rows:
        return

    # Obtener valores segun arquitectura y test
    groups = defaultdict(list)
    for row in rows:
        key = (row["test"], row["protocol"])
        groups[key].append(float(row["value"]))
    
    # Obtener valores solo por test
    by_test = defaultdict(dict)
    for (test, protocol), values in groups.items():
        by_test[test][protocol] = values

    print("Resultados del fichero: " + filename)

    for test in sorted(by_test.keys()):
        print("\n  [{}]".format(test))
        for protocol in sorted(by_test[test].keys()):
            print_stats(protocol.upper(), by_test[test][protocol])

if __name__ == "__main__":
    analyze("benchmark_echo.csv")
    analyze("benchmark_stream.csv")