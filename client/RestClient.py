import time
import json
import requests
import numpy as np


SERVER = "http://0.0.0.0:8080"

def now_ns():
    return (time.time() * 1000000000)

def parse_sse_line(line):
    
    if not line or line.startswith(":"):
        return None, None

    line_values = line.strip().split(":", 1)

    if len(line_values) < 2:
        return None, None

    return line_values[0].strip(), line_values[1].strip()

def benchmark_echo(invocations=1000, excluded=10):
    rtts_ns = []

    print("BENCHMARK ECHO REST | invocaciones: " + str(invocations) + " excluidas: " + str(excluded))

    # Prueba con 64 bytes (igual que para gRPC) 
    payload = "x" * 64

    session = requests.Session()

    for i in range(invocations):

        ts = now_ns()

        response = session.get(SERVER + "/echo",
            params={"data": payload, "ts": ts}, timeout=5)

        response.raise_for_status()
        body = response.json()

        rtt_ns = now_ns() - ts
        
        if i >= excluded:
            rtts_ns.append(rtt_ns)
        else:
            print("Invocacion excluida {:3d}/{} - {:.3f} ms".format(i+1, excluded, rtt_ns / 1e6))
        
    session.close()

    rtts_ms = np.array(rtts_ns, dtype=np.float64) / 1e6

    print("\nResultados (n={})".format(len(rtts_ms)))
    print("  Media:   {:.3f} ms".format(np.mean(rtts_ms)))
    print("  Std dev: {:.3f} ms".format(np.std(rtts_ms)))
    print("  Min:     {:.3f} ms".format(np.min(rtts_ms)))
    print("  Max:     {:.3f} ms".format(np.max(rtts_ms)))
    print("  P50:     {:.3f} ms".format(np.percentile(rtts_ms, 50)))
    print("  P95:     {:.3f} ms".format(np.percentile(rtts_ms, 95)))
    print("  P99:     {:.3f} ms".format(np.percentile(rtts_ms, 99)))

    return rtts_ms

def benchmark_stream_once():
    arrival_times_ns = []
    current_data = None

    response = requests.get(SERVER + "/stream", stream=True, timeout=30)
    response.raise_for_status()

    # Devuelve cada linea de un byte del servidor
    for raw_line in response.iter_lines(chunk_size=1):
        if isinstance(raw_line, bytes):
            line = raw_line.decode("utf-8")
        else:
            line = raw_line
        
        field, value = parse_sse_line(line)

        if field == "data":
            current_data = value
        
        elif field is None and current_data is not None:
            arrival_times_ns.append(now_ns())
            current_data = None
        
    inter_ms = []
    for i in range(1, len(arrival_times_ns)):
        diff = (arrival_times_ns[i] - arrival_times_ns[i - 1]) / 1e6
        inter_ms.append(diff)

    t_total_ms = (arrival_times_ns[-1] - arrival_times_ns[0]) / 1e6

    return {
        "t_total_ms": t_total_ms,
        "inter_ms":   np.array(inter_ms, dtype=np.float64),
        "n_received": len(arrival_times_ns)
    }

def benchmark_stream(total_runs=10):
    all_inter = []
    totals_ms = []

    print("BENCHMARK STREAMING REST | " + str(total_runs) + " ejecuciones de 100 valores a 10Hz")

    for run in range(total_runs):
        result = benchmark_stream_once()
        all_inter.extend(result["inter_ms"].tolist())
        totals_ms.append(result["t_total_ms"])

        print("  Ejecucion {:2d}/{} - total: {:7.1f} "
            "ms inter media: {:.2f} ms recibidos: {}".format(
                run + 1, total_runs, result["t_total_ms"], 
                float(np.mean(result["inter_ms"])), result["n_received"]
            )
        )
    
    inter = np.array(all_inter, dtype=np.float64)
    total = np.array(totals_ms, dtype=np.float64)

    print("\nInter-arrival time:")
    print("  Media:   {:.2f} ms".format(float(np.mean(inter))))
    print("  Std dev: {:.2f} ms".format(float(np.std(inter))))
    print("  Min:     {:.2f} ms".format(float(np.min(inter))))
    print("  Max:     {:.2f} ms".format(float(np.max(inter))))
    print("  P50:     {:.2f} ms".format(float(np.percentile(inter, 50))))
    print("  P95:     {:.2f} ms".format(float(np.percentile(inter, 95))))
    print("  P99:     {:.2f} ms".format(float(np.percentile(inter, 99))))

    print("\nTiempo total por ejecucion:")
    print("  Media:   {:.1f} ms".format(float(np.mean(total))))
    print("  Std dev: {:.1f} ms".format(float(np.std(total))))
    print("  Min:     {:.1f} ms".format(float(np.min(total))))
    print("  Max:     {:.1f} ms".format(float(np.max(total))))
    print("  P50:     {:.2f} ms".format(float(np.percentile(total, 50))))
    print("  P95:     {:.2f} ms".format(float(np.percentile(total, 95))))
    print("  P99:     {:.2f} ms".format(float(np.percentile(total, 99))))

    return inter

def main():

    # Verificar que el servidor esta disponible antes de empezar
    try:
        r = requests.get(SERVER + "/echo", params={"data": "test", "ts": 0},
                         timeout=3)
        r.raise_for_status()
        print("Conectado a {}".format(SERVER))
    except requests.exceptions.ConnectionError:
        print("Error: no se puede conectar a {}".format(SERVER))
        return
    except requests.exceptions.Timeout:
        print("Error: timeout conectando a {}".format(SERVER))
        return
import time
import json
import requests
import numpy as np


SERVER = "http://0.0.0.0:8080"

def now_ns():
    return (time.time() * 1000000000)

def parse_sse_line(line):
    
    if not line or line.startswith(":"):
        return None, None

    line_values = line.strip().split(":", 1)

    if len(line_values) < 2:
        return None, None

    return line_values[0].strip(), line_values[1].strip()

def benchmark_echo(invocations=1000, excluded=10):
    rtts_ns = []

    print("BENCHMARK ECHO REST | invocaciones: " + str(invocations) + " excluded: " + str(excluded))

    # Prueba con 64 bytes (igual que para gRPC) 
    payload = "x" * 64

    session = requests.Session()

    for i in range(invocations):

        ts = now_ns()

        response = session.get(SERVER + "/echo",
            params={"data": payload, "ts": ts}, timeout=5)

        response.raise_for_status()
        body = response.json()

        rtt_ns = now_ns() - ts
        
        if i >= excluded:
            rtts_ns.append(rtt_ns)
        else:
            print("Valor excluido {:3d}/{} - {:.3f} ms".format(i+1, excluded, rtt_ns / 1e6))
        
    session.close()

    rtts_ms = np.array(rtts_ns, dtype=np.float64) / 1e6

    print("\nResultados (n={})".format(len(rtts_ms)))
    print("  Media:   {:.3f} ms".format(np.mean(rtts_ms)))
    print("  Std dev: {:.3f} ms".format(np.std(rtts_ms)))
    print("  Min:     {:.3f} ms".format(np.min(rtts_ms)))
    print("  Max:     {:.3f} ms".format(np.max(rtts_ms)))
    print("  P50:     {:.3f} ms".format(np.percentile(rtts_ms, 50)))
    print("  P95:     {:.3f} ms".format(np.percentile(rtts_ms, 95)))
    print("  P99:     {:.3f} ms".format(np.percentile(rtts_ms, 99)))

    return rtts_ms

def benchmark_stream_once():
    arrival_times_ns = []
    current_data = None

    response = requests.get(SERVER + "/stream", stream=True, timeout=30)
    response.raise_for_status()

    # Devuelve cada linea de un byte del servidor
    for raw_line in response.iter_lines(chunk_size=1):
        if isinstance(raw_line, bytes):
            line = raw_line.decode("utf-8")
        else:
            line = raw_line
        
        field, value = parse_sse_line(line)

        if field == "data":
            current_data = value
        
        elif field is None and current_data is not None:
            arrival_times_ns.append(now_ns())
            current_data = None
        
    inter_ms = []
    for i in range(1, len(arrival_times_ns)):
        diff = (arrival_times_ns[i] - arrival_times_ns[i - 1]) / 1e6
        inter_ms.append(diff)

    t_total_ms = (arrival_times_ns[-1] - arrival_times_ns[0]) / 1e6

    return {
        "t_total_ms": t_total_ms,
        "inter_ms":   np.array(inter_ms, dtype=np.float64),
        "n_received": len(arrival_times_ns)
    }

def benchmark_stream(total_runs=10):
    all_inter = []
    totals_ms = []

    print("BENCHMARK STREAMING REST | " + str(total_runs) + " ejecuciones de 100 valores a 10Hz")

    for run in range(total_runs):
        result = benchmark_stream_once()
        all_inter.extend(result["inter_ms"].tolist())
        totals_ms.append(result["t_total_ms"])

        print("  Ejecucion {:2d}/{} - total: {:7.1f} "
            "ms inter media: {:.2f} ms recibidos: {}".format(
                run + 1, total_runs, result["t_total_ms"], 
                float(np.mean(result["inter_ms"])), result["n_received"]
            )
        )
    
    inter = np.array(all_inter, dtype=np.float64)
    total = np.array(totals_ms, dtype=np.float64)

    print("\nInter-arrival time:")
    print("  Media:   {:.2f} ms".format(float(np.mean(inter))))
    print("  Std dev: {:.2f} ms".format(float(np.std(inter))))
    print("  Min:     {:.2f} ms".format(float(np.min(inter))))
    print("  Max:     {:.2f} ms".format(float(np.max(inter))))
    print("  P50:     {:.2f} ms".format(float(np.percentile(inter, 50))))
    print("  P95:     {:.2f} ms".format(float(np.percentile(inter, 95))))
    print("  P99:     {:.2f} ms".format(float(np.percentile(inter, 99))))

    print("\nTiempo total por ejecucion:")
    print("  Media:   {:.1f} ms".format(float(np.mean(total))))
    print("  Std dev: {:.1f} ms".format(float(np.std(total))))
    print("  Min:     {:.1f} ms".format(float(np.min(total))))
    print("  Max:     {:.1f} ms".format(float(np.max(total))))
    print("  P50:     {:.2f} ms".format(float(np.percentile(total, 50))))
    print("  P95:     {:.2f} ms".format(float(np.percentile(total, 95))))
    print("  P99:     {:.2f} ms".format(float(np.percentile(total, 99))))

    return inter

def main():

    # Verificar que el servidor esta disponible antes de empezar
    try:
        r = requests.get(SERVER + "/echo", params={"data": "test", "ts": 0},
                         timeout=3)
        r.raise_for_status()
        print("Conectado a {}".format(SERVER))
    except requests.exceptions.ConnectionError:
        print("Error: no se puede conectar a {}".format(SERVER))
        return
    except requests.exceptions.Timeout:
        print("Error: timeout conectando a {}".format(SERVER))
        return

    benchmark_echo(invocations=1000, excluded=10)
    benchmark_stream(total_runs=10)


if __name__ == "__main__":
    main()

    benchmark_echo(invocations=1000, excluded=10)
    benchmark_stream(total_runs=10)


if __name__ == "__main__":
    main()
