#pragma once

#include <grpcpp/grpcpp.h>
#include "service.grpc.pb.h"

class BenchmarkServiceImpl final
    : public benchmark::BenchmarkService::Service {

public:
    // Unary echo
    grpc::Status Echo(
        grpc::ServerContext*           context,
        const benchmark::EchoRequest*  request,
        benchmark::EchoResponse*       response) override;

    // Server-streaming
    grpc::Status StreamInts(
        grpc::ServerContext*                         context,
        const benchmark::StreamRequest*              request,
        grpc::ServerWriter<benchmark::StreamResponse>*  writer) override;
};