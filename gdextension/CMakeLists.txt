cmake_minimum_required(VERSION 3.20)
project(cpplite_gdextension LANGUAGES CXX)

# godot-cpp 10: cílová verze API Godotu (musí odpovídat game/project.godot → 4.7)
set(GODOTCPP_API_VERSION "4.7" CACHE STRING "Godot API version" FORCE)
# cpplite interně používá výjimky (chyby za běhu kouzla) – nesmí se vypnout
set(GODOTCPP_DISABLE_EXCEPTIONS OFF CACHE BOOL "" FORCE)

add_subdirectory(godot-cpp)
add_subdirectory(${CMAKE_CURRENT_SOURCE_DIR}/../cpplite ${CMAKE_CURRENT_BINARY_DIR}/cpplite)

add_library(cpplite_gdext SHARED
    src/cpplite_runtime.cpp
    src/cpplite_runtime.hpp
    src/variant_convert.cpp
    src/variant_convert.hpp
    src/register_types.cpp
)
target_link_libraries(cpplite_gdext PRIVATE godot-cpp cpplite)
if(MSVC)
    target_compile_options(cpplite_gdext PRIVATE /utf-8)
endif()

get_target_property(GODOTCPP_SUFFIX godot-cpp GODOTCPP_SUFFIX)
set(OUTPUT_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../game/bin/")

set_target_properties(cpplite_gdext PROPERTIES
    CXX_STANDARD 17
    CXX_EXTENSIONS OFF
    CXX_VISIBILITY_PRESET ${GODOTCPP_SYMBOL_VISIBILITY}
    POSITION_INDEPENDENT_CODE ON
    BUILD_RPATH_USE_ORIGIN ON
    LINK_SEARCH_START_STATIC ON
    LINK_SEARCH_END_STATIC ON
    LIBRARY_OUTPUT_DIRECTORY "$<1:${OUTPUT_DIR}>"
    RUNTIME_OUTPUT_DIRECTORY "$<1:${OUTPUT_DIR}>"
    PDB_OUTPUT_DIRECTORY "$<1:${OUTPUT_DIR}>"
    PREFIX "lib"
    OUTPUT_NAME "cpplite${GODOTCPP_SUFFIX}"
)
