cmake_minimum_required(VERSION 3.16)

project(CPS LANGUAGES C CXX)

# Automatically include every C and C++ source under src/, including
# sources in subdirectories. CONFIGURE_DEPENDS makes CMake re-scan the
# directory when files are added or removed.
file(GLOB_RECURSE CPS_SOURCES CONFIGURE_DEPENDS
    "${CMAKE_CURRENT_SOURCE_DIR}/src/*.c"
    "${CMAKE_CURRENT_SOURCE_DIR}/src/*.cpp"
)

add_library(cps_runtime STATIC ${CPS_SOURCES})

include_directories(
    ${CMAKE_CURRENT_SOURCE_DIR}/include
    # ${CMAKE_CURRENT_SOURCE_DIR}/src
)

target_compile_features(cps_runtime PUBLIC cxx_std_17)

# src/main.c is included like every other source. It expects a generated CPS
# program to provide Main(Array argv) when the final executable is linked.

link_libraries(cps_runtime)
add_executable(test "./test.cpp")