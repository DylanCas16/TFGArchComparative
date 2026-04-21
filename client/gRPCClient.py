import sys
import os
# Añadir el path para poder importar los ficheros generados
sys.path.insert(0,os.path.join(os.path.dirname(__file__), "generated"))
import service_pb2
import service_pb2_grpc
import grpc
import time
import datetime
import numpy as np
from csv_utils import save_to_csv


SERVER = "0.0.0.0:50000"

def now_ns():
    return int(time.time() * 1000000000)

def benchmark_echo(stub, invocations=1000, excluded=10):
    rtts_ns = []

    print("BENCHMARK ECHO gRPC | invocaciones: " + str(invocations) + " excluidas: " + str(excluded))

    # Prueba con 64 bytes (igual que para REST) 
    payload = b"x" * 64

    for i in range(invocations):
        
        ts = now_ns()

        response = stub.Echo(service_pb2.EchoRequest(payload=payload, client_ts=ts))

        rtt_ns = now_ns() - ts

        # Verificar que el servidor ha devuelto el timestamp correcto
        assert response.client_ts == ts, \
            "Timestamp alterado: enviado={} recibido={}".format(ts, response.client_ts)

        if i >= excluded:
            rtts_ns.append(rtt_ns)
        else:
            print("Invocacion excluida {:3d}/{} - {:.3f} ms".format(i+1, excluded, rtt_ns / 1e6))
    
    rtts_ms = np.array(rtts_ns, dtype=np.float64) / 1e6

    print("\nResultados (n={})".format(len(rtts_ms)))
    print("  Media:   {:.3f} ms".format(np.mean(rtts_ms)))
    print("  Std dev: {:.3f} ms".format(np.std(rtts_ms)))
    print("  Min:     {:.3f} ms".format(np.min(rtts_ms)))
    print("  Max:     {:.3f} ms".format(np.max(rtts_ms)))
    print("  P50:     {:.3f} ms".format(np.percentile(rtts_ms, 50)))
    print("  P95:     {:.3f} ms".format(np.percentile(rtts_ms, 95)))
    print("  P99:     {:.3f} ms".format(np.percentile(rtts_ms, 99)))

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    rows = [[timestamp, "grpc", "echo", round(v, 6)] for v in rtts_ms.tolist()]
    save_to_csv("benchmark_echo.csv", rows)
    
    return rtts_ms

def benchmark_stream_once(stub):
    arrival_times_ns = []

    for value in stub.StreamInts(service_pb2.StreamRequest(count=100, frequency_hz=10)):

        arrival_times_ns.append(now_ns())

        # Verificar que el sequence es correcto sin perdidas
        expected = len(arrival_times_ns) - 1
        assert value.sequence == expected, \
            "Secuencia incorrecta: esperado={} recibido={}".format(expected, value.sequence)
        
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

def benchmark_stream(stub, total_runs=10):
    all_inter = []
    totals_ms = []

    print("BENCHMARK STREAMING gRPC | " + str(total_runs) + " ejecuciones de 100 valores a 10Hz")

    for run in range(total_runs):
        result = benchmark_stream_once(stub)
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

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    rows = [[timestamp, "grpc", "stream", round(v, 6)] for v in inter.tolist()]
    save_to_csv("benchmark_stream.csv", rows)

    return inter

def main():
    channel = grpc.insecure_channel(SERVER)
    stub = service_pb2_grpc.BenchmarkServiceStub(channel)

    try:
        grpc.channel_ready_future(channel).result(timeout=5)
        print("Servidor conectado a " + SERVER)
    except grpc.FutureTimeoutError:
        print("Error: no se pudo conectar al servidor en " + SERVER)
        channel.close()
        return
    
    benchmark_echo(stub, 1000, 10)
    benchmark_stream(stub, 10)

    channel.close()

    return

if __name__ == "__main__":
    main()