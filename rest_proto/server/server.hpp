#pragma once

#include <microhttpd.h>
#include <string>
#include <chrono>


struct SseContext {
    int actual;
    int total;
    int period_us;
    bool started;

    std::chrono::steady_clock::time_point next_send;

    SseContext(int total, int hz):
        actual(0),
        total(total),
        period_us(1000000 / hz),
        started(false)
    {}
};

class RestServer {
    public:
        explicit RestServer(int port);
        ~RestServer();

        bool start();
        void stop();

    private:
        int port_;
        MHD_Daemon* daemon_;

        // Callback principal
        static int requestCallback(
            void* cls, MHD_Connection* connection,
            const char* url, const char* method,
            const char* version, const char* upload_data,
            size_t* upload_data_size, void** con_cls
        );

        // Pasa el siguiente dato de SSE al cliente
        static ssize_t sseContentCallback(void* cls, uint64_t pos, char* buf, size_t max);

        // Limpia y cierra la conexiÓn SSE
        static void sseFreeCallback(void* cls);

        int handleRequest(
            MHD_Connection* connection, const char* url,
            const char* method, void** con_cls
        );

        // GET /echo
        int handleEcho(MHD_Connection* connection);

        // GET /stream
        int handleStream(MHD_Connection* connection);

        // Helper para envÍo de respuesta
        int sendJson(MHD_Connection* connection, unsigned int status, const std::string& body);

        // Helper para errores
        int sendError(MHD_Connection* connection, unsigned int status, const char* message);
};

