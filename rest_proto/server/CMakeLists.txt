find_package(Threads REQUIRED)

add_executable(server
    main.cpp
    server.cpp
)

target_include_directories(server PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}
)

target_link_libraries(server PRIVATE
    microhttpd
    json-c12
    Threads::Threads
)