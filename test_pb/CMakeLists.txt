cmake_minimum_required(VERSION 3.10)
project(test_pb)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# 找 protobuf 和 absl
find_package(Protobuf REQUIRED)
find_package(absl CONFIG REQUIRED)

# 生成 protobuf C++ 代码
PROTOBUF_GENERATE_CPP(PROTO_SRCS PROTO_HDRS
    ${CMAKE_CURRENT_SOURCE_DIR}/proto/tutorial.proto)

add_executable(test_pb
    main.cpp
    ${PROTO_SRCS}
)

target_include_directories(test_pb PRIVATE
    ${CMAKE_CURRENT_BINARY_DIR}
    ${CMAKE_CURRENT_SOURCE_DIR}
)

# 链接 protobuf 和 abseil
target_link_libraries(test_pb
    protobuf::libprotobuf
    absl::log_internal_message
    absl::log_internal_check_op
)
