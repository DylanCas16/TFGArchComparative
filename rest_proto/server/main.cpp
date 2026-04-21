#include <iostream>
#include <thread>
#include <csignal>
#include "server.hpp"


static volatile float running = true;
static void signalHandler(int) { running = false; }

int main() {
    signal(SIGINT, signalHandler);
    signal(SIGTERM, signalHandler);

    RestServer server(8080);

    if (!server.start()) {
        std::cerr << "Error: no se pudo iniciar el servidor en 0.0.0.0:8080" << std::endl;
        return 1;
    }

    std::cout << "Servidor REST escuchando en http://0.0.0.0:8080" << std::endl;
    std::cout << "  GET /echo?payload=xxx&ts=nnn" << std::endl;
    std::cout << "  GET /stream  (SSE, 100 enteros a 10 Hz)" << std::endl;
    std::cout << "Ctrl+C para parar" << std::endl;

    while (running) {
        std::this_thread::sleep_for(std::chrono::milliseconds(100));
    }

    std::cout << "\nParando servidor...\n";
    server.stop();
    return 0;
}