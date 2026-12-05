cmake_minimum_required(VERSION 3.20)
project(OpenROADCUDD VERSION 3.0.0 LANGUAGES C)

if(NOT WIN32 OR NOT CMAKE_SIZEOF_VOID_P EQUAL 8)
  message(FATAL_ERROR "This CUDD configuration is for 64-bit Windows")
endif()

file(GLOB sources
  "${CUDD_SOURCE_DIR}/cudd/cudd*.c"
  "${CUDD_SOURCE_DIR}/epd/epd.c"
  "${CUDD_SOURCE_DIR}/mtr/mtr*.c"
  "${CUDD_SOURCE_DIR}/st/st.c"
  "${CUDD_SOURCE_DIR}/util/*.c"
)
add_library(cudd STATIC ${sources})
target_compile_features(cudd PRIVATE c_std_17)
target_compile_definitions(cudd PRIVATE WIN32_LEAN_AND_MEAN NOMINMAX _CRT_SECURE_NO_WARNINGS)
target_include_directories(cudd PRIVATE
  "${CMAKE_CURRENT_BINARY_DIR}"
  "${CUDD_SOURCE_DIR}/cudd"
  "${CUDD_SOURCE_DIR}/epd"
  "${CUDD_SOURCE_DIR}/mtr"
  "${CUDD_SOURCE_DIR}/st"
  "${CUDD_SOURCE_DIR}/util"
)
configure_file(config.h.in config.h @ONLY)

install(TARGETS cudd ARCHIVE DESTINATION lib)
install(FILES "${CUDD_SOURCE_DIR}/cudd/cudd.h" DESTINATION include)
