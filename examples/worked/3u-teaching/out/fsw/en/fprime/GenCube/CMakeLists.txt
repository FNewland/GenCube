# GenCube F Prime library: unit ports and the bus driver interfaces F Prime lacks.
set(SOURCE_FILES
  "${CMAKE_CURRENT_LIST_DIR}/Ports/UnitPorts.fpp"
  "${CMAKE_CURRENT_LIST_DIR}/Bus/Bus.fpp"
)
register_fprime_module()
