#include "server.hpp"
#include <json-c12/json.h>
#include <cstring>
#include <cstdio>
#include <thread>
#include <chrono>
#include <iostream>


RestServer::RestServer(int port): port_(port), daemon_(nullptr) {}
RestServer::~RestServer() { stop(); }

bool RestServer::start() {
    daemon_ = MHD_start_daemon(
        MHD_USE_THREAD_PER_CONNECTION, port_,
        NULL, NULL, &RestServer::requestCallback,
        this, MHD_OPTION_END
    );

    return daemon_ != nullptr;
}

void RestServer::stop() {
    if (daemon_) {
        MHD_stop_daemon(daemon_);
        daemon_ = nullptr;
    }
}

int RestServer::requestCallback(
    void* cls, MHD_Connection* connection,
    const char* url, const char* method,
    const char* version, const char* upload_data,
    size_t* upload_data_size, void** con_cls
) {
    if (*con_cls == nullptr) {
        static int marker = 1;
        *con_cls = &marker;
        return MHD_YES;
    }

    // Convertir contexto a su tipo original
    RestServer* self = static_cast<RestServer*>(cls);

    // Entrada al servidor real con el contexto completo
    return self->handleRequest(connection, url, method, con_cls);
}

int RestServer::handleRequest(
    MHD_Connection* connection, const char* url,
    const char* method, void** con_cls
) {
    if (strcmp(method, "GET") != 0) {
        return sendError(connection, 405, "Solo se acepta metodo GET");
    }

    if (strcmp(url, "/echo") == 0) return handleEcho(connection);
    if (strcmp(url, "/stream") == 0) return handleStream(connection);

    return sendError(connection, 404, "Url invalida");
}

int RestServer::handleEcho(MHD_Connection* connection){
    const char* payload = MHD_lookup_connection_value(connection, MHD_GET_ARGUMENT_KIND, "data");
    const char* timestamp_string = MHD_lookup_connection_value(connection, MHD_GET_ARGUMENT_KIND, "ts");

    if (payload == nullptr) payload = "";
    
    int timestamp = 0;
    if (timestamp_string != nullptr) {
        timestamp = static_cast<int>(strtoll(timestamp_string, nullptr, 10));
    }

    json_object* root = json_object_new_object();
    
    json_object_object_add(root, "payload", json_object_new_string(payload));
    json_object_object_add(root, "timestamp", json_object_new_int(timestamp));

    std::string body(json_object_to_json_string(root));
    json_object_put(root);

    return sendJson(connection, 200, body);
}

int RestServer::handleStream(MHD_Connection* connection) {
    SseContext* context = new SseContext(100, 10);

    MHD_Response* response = MHD_create_response_from_callback(
        MHD_SIZE_UNKNOWN, 4096, &RestServer::sseContentCallback,
        context, &RestServer::sseFreeCallback
    );

    if (!response) {
        delete context;
        return sendError(connection, 500, "Stream error");
    }

    MHD_add_response_header(response, "Content-Type", "text/event-stream");
    MHD_add_response_header(response, "Cache-Control",  "no-cache");
    MHD_add_response_header(response, "Connection", "keep-alive");
    MHD_add_response_header(response, "Access-Control-Allow-Origin", "*");

    int ret = MHD_queue_response(connection, 200, response);
    MHD_destroy_response(response);

    return ret;
}

ssize_t RestServer::sseContentCallback(void* cls, uint64_t pos, char* buf, size_t max)
{
    SseContext* context = static_cast<SseContext*>(cls);

    if (context->actual >= context->total) return MHD_CONTENT_READER_END_OF_STREAM;

    if (!context->started) {
        context->next_send = std::chrono::steady_clock::now();
        context->started = true;
    }

    std::this_thread::sleep_until(context->next_send);

    json_object* data = json_object_new_object();

    json_object_object_add(data, "value", json_object_new_int(context->actual));

    const char* json_string = json_object_to_json_string(data);

    char message[512];
    int message_length = snprintf(message, sizeof(message),
        "id: %d\ndata: %s\n\n", context->actual, json_string);

    json_object_put(data);

    if (message_length < 0 || static_cast<size_t>(message_length) > max) {
        return MHD_CONTENT_READER_END_WITH_ERROR;
    }

    memcpy(buf, message, static_cast<size_t>(message_length));

    context->actual++;
    context->next_send += std::chrono::microseconds(context->period_us); // Calcular prÓximo envÍo

    return static_cast<ssize_t>(message_length);
}

void RestServer::sseFreeCallback(void* cls) {
    SseContext* context = static_cast<SseContext*>(cls);
    delete(context);
}

int RestServer::sendJson(MHD_Connection* connection, unsigned int status, const std::string& body)
{
    MHD_Response* response = MHD_create_response_from_buffer(
        body.size(), const_cast<char*>(body.c_str()), MHD_RESPMEM_MUST_COPY
    );

    MHD_add_response_header(response, "Content-Type", "application/json");
    MHD_add_response_header(response, "Access-Control-Allow-Origin", "*");

    int ret = MHD_queue_response(connection, status, response);
    MHD_destroy_response(response);

    return ret;
}

int RestServer::sendError(MHD_Connection* connection, unsigned int status, const char* message)
{
    return sendJson(connection, status, std::string('{"error": "' + message + '"}'));
}