# Optional build-only target; use CMAKE_PROJECT_sbert_search_INCLUDE.
function(add_q8_benchmark)
    add_executable(q8_hnsw_scale
        "${CMAKE_CURRENT_FUNCTION_LIST_DIR}/q8_hnsw_scale.cpp")
    target_link_libraries(q8_hnsw_scale
        PRIVATE sbert_core Threads::Threads)
    set_target_properties(q8_hnsw_scale PROPERTIES
        RUNTIME_OUTPUT_DIRECTORY "${CMAKE_CURRENT_FUNCTION_LIST_DIR}")
endfunction()

cmake_language(DEFER CALL add_q8_benchmark)
