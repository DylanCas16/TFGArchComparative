import os
import csv
import numpy as np
from collections import defaultdict
import matplotlib.pyplot as plot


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

def plot_histogram(filename, title):
    rows = load_csv(filename)
    if not rows:
        return

    # Agrupar por protocolo
    groups = defaultdict(list)
    for row in rows:
        groups[row["protocol"]].append(float(row["value"]))

    protocols = sorted(groups.keys())
    colors = {"grpc": "blue", "rest": "red"}

    fig, axes = plot.subplots(1, len(protocols), figsize=(7 * len(protocols), 5))
    fig.suptitle(title, fontsize=14)

    # Si solo hay un protocolo axes no es una lista, lo normalizamos
    if len(protocols) == 1:
        axes = [axes]

    for ax, protocol in zip(axes, protocols):
        v = np.array(groups[protocol], dtype=np.float64)
        mean = np.mean(v)
        p50 = np.percentile(v, 50)
        p95 = np.percentile(v, 95)
        p99 = np.percentile(v, 99)
        color = colors.get(protocol, "gray")

        ax.hist(v, bins=50, alpha=0.6, color=color)
        ax.axvline(mean, color="black", linestyle="--", linewidth=1.5,
                   label="Mean ({:.2f} ms)".format(mean))
        ax.axvline(p50, color="green", linestyle="--", linewidth=1.5,
                   label="P50 ({:.2f} ms)".format(p50))
        ax.axvline(p95, color="yellow", linestyle="--", linewidth=1.5,
                   label="P95 ({:.2f} ms)".format(p95))
        ax.axvline(p99, color="orange", linestyle="--",  linewidth=1.5,
                   label="P99 ({:.2f} ms)".format(p99))

        ax.set_title(protocol.upper())
        ax.set_xlabel("ms")
        ax.set_ylabel("Frequency")
        ax.legend()

    plot.tight_layout()

    output = os.path.join(os.path.dirname(filename), title.replace(" ", "_") + ".png")
    plot.savefig(output)
    print("Histogram saved on: " + output)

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
    plot_histogram("benchmark_echo.csv", "Echo Histogram")
    plot_histogram("benchmark_stream.csv", "Stream Histogram")