find_package(Threads REQUIRED)

find_package(gRPC CONFIG REQUIRED)
find_package(Protobuf CONFIG REQUIRED)

add_executable(server
    main.cpp
    server.cpp
    ${CMAKE_CURRENT_SOURCE_DIR}/service.pb.cc
    ${CMAKE_CURRENT_SOURCE_DIR}/service.grpc.pb.cc
)

target_include_directories(server PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}
)

target_link_libraries(server PRIVATE
    gRPC::grpc++
    protobuf::libprotobuf
    Threads::Threads
)