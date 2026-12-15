# Table-driven device manager core. Builds as a plain static library on a host
# (cmake -S fsw/lib/gencube_dm -B out) and as an F Prime module inside a deployment.
if(COMMAND register_fprime_module)
  set(SOURCE_FILES "${CMAKE_CURRENT_LIST_DIR}/gencube_dm.cpp")
  register_fprime_module()
else()
  cmake_minimum_required(VERSION 3.16)
  project(gencube_dm CXX)
  add_library(gencube_dm STATIC gencube_dm.cpp)
  target_include_directories(gencube_dm PUBLIC ${CMAKE_CURRENT_LIST_DIR})
  target_compile_features(gencube_dm PUBLIC cxx_std_11)
endif()
