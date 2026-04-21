#include "server.hpp"
#include <chrono>
#include <thread>
#include <iostream>


grpc::Status BenchmarkServiceImpl::Echo(
    grpc::ServerContext*           context,
    const benchmark::EchoRequest*  request,
    benchmark::EchoResponse*       response)
{
    response->set_payload(request->payload());
    response->set_client_ts(request->client_ts());
    return grpc::Status::OK;
}

grpc::Status BenchmarkServiceImpl::StreamInts(
    grpc::ServerContext*                         context,
    const benchmark::StreamRequest*              request,
    grpc::ServerWriter<benchmark::StreamResponse>*  writer)
{
    const int count        = request->count();
    const int frequency_hz = request->frequency_hz();

    // 10 Hz = 100.000 microsegundos entre cada envío
    const int period_us = 1000000 / frequency_hz;
    
    std::chrono::steady_clock::time_point next_send = std::chrono::steady_clock::now();

    for (int i = 0; i < count; ++i) {

        if (context->IsCancelled()) {
            return grpc::Status::CANCELLED;
        }

        // ConstrucciÓn del mensaje
        benchmark::StreamResponse val;
        val.set_value(i);
        val.set_sequence(i);

        if (!writer->Write(val)) {
            return grpc::Status(
                grpc::StatusCode::UNAVAILABLE,
                "client disconnected"
            );
        }

        // CÁlculo el instante del próximo envío
        next_send += std::chrono::microseconds(period_us);
        std::this_thread::sleep_until(next_send);
    }

    return grpc::Status::OK;
}