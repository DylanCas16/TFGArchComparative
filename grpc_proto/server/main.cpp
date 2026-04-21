#include <grpcpp/grpcpp.h>
#include "server.hpp"
#include <iostream>
#include <memory>
#include <string>


int main() {
    const std::string address = "0.0.0.0:50000";

    BenchmarkServiceImpl service;
    grpc::ServerBuilder builder;

    builder.AddListeningPort(address, grpc::InsecureServerCredentials()); // Para escucha sin TLS.
    builder.RegisterService(&service);

    std::unique_ptr<grpc::Server> server(builder.BuildAndStart());

    if (!server) {
        std::cerr << "Error: no se ha podido inciar el servidor en el puerto" << address << std::endl;
        return 1;
    }

    std::cout << "Servidor gRPC escuchando en el puerto " << address << std::endl;
    
    // Espera hasta que se cierre la conexiÓn
    server->Wait();

    return 0;
}