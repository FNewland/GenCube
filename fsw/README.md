# GenCube flight software: the F Prime side

Français : [README.fr.md](README.fr.md)

This folder holds what is written by hand and shared by every mission. Components for a mission are generated and are not kept here.

| Path | Content |
|---|---|
| `lib/gencube_dm/` | The table-driven device manager core: portable C++11, no dependency on F Prime or on an operating system. It builds requests, checks and slices replies, cuts byte streams into frames and runs the transaction patterns as a state machine driven by `tick()`. One constant table per unit record replaces a hand-written driver |
| `GenCube/Ports/UnitPorts.fpp` | Ports an application component uses to reach any device manager |
| `GenCube/Bus/Bus.fpp` | Bus driver interfaces F Prime has none for: packet buses (CAN, CSP) and analogue and discrete lines. I2C, SPI, GPIO and byte streams use `Drv/Interfaces` of F Prime |
| `generated/` | Where the components of a mission land; nothing in it is committed |

## One bus driver interface per transport

| Transport | Interface on the device manager | Reference driver in the generated topology |
|---|---|---|
| I2C | `Drv.I2c`, `Drv.I2cWriteRead` | `Drv.LinuxI2cDriver` |
| SPI | `Drv.SpiWriteRead` | `Drv.LinuxSpiDriver` |
| UART, RS-422, RS-485 | byte stream client ports of `Drv/Interfaces/ByteStreamDriver.fpp` | `Drv.PosixUartDriver` |
| CAN, CSP | `GenCube.PacketWriteRead` | `GenCube.PacketBusDriver` (model only) |
| Analogue and discrete lines | `GenCube.AnalogueRead`, `GenCube.LineWrite`, `GenCube.LineRead` | `GenCube.AnalogueIoDriver` (model only) |

The two GenCube drivers are FPP models without C++. Writing them is board work: a CAN driver for the chosen computer, libcsp behind `PacketWriteRead` for CSP units, the converter and timer drivers behind the line ports.

## Building against an F Prime checkout

These steps have not been run: no F Prime deployment was built in the workspace where this was written. The FPP models were checked with `fpp-check` 4.0.0a2 against the F Prime commit of 14 December 2026, and the handler declarations of the generated skeletons were compared with the base classes written by `fpp-to-cpp`.

1. Create or open an F Prime project (`fprime-bootstrap project`), with the tools of its `requirements.txt` installed.
2. Generate the mission: `python -m gencube.fsw mission MISSION.yaml -o OUT --fprime-root <project>/lib/fprime`. With `--fprime-root` the generated FPP is checked before you build.
3. Copy or link `OUT/fprime` into the project (for example as `GenCubeUnits/`) and add to the project's `project.cmake`:
   ```cmake
   add_fprime_subdirectory("${CMAKE_CURRENT_LIST_DIR}/GenCubeUnits/lib/gencube_dm")
   add_fprime_subdirectory("${CMAKE_CURRENT_LIST_DIR}/GenCubeUnits/GenCube")
   add_fprime_subdirectory("${CMAKE_CURRENT_LIST_DIR}/GenCubeUnits/Components/<each component>")
   ```
4. In the deployment topology, import the generated one (`import <Mission>.<Mission>Units`), connect the rate group cycle input and the command, event, telemetry and time ports of each manager with the usual pattern connections, and replace the reference bus driver instances by those of your board.
5. Write the hooks listed in `OUT/HOOKS.md`. Each is marked `HAND-WRITTEN` in the component source.
6. Build, then test each manager against its Python simulator or the bench unit before trusting it.

The core alone builds on a host with `cmake -S fsw/lib/gencube_dm -B out && cmake --build out`. `python -m gencube.fsw golden -o DIR --run` compiles it with the tables of every public unit record and compares it with the Python reference.

## Which boards F Prime supports

From GenCube research note 04, read on the F Prime platform page in November 2026: Linux on Raspberry Pi and x86; VxWorks 7 on BeagleBone Black and PolarFire SoC; FreeRTOS on Feather M4; Zephyr on Pi Pico, Pico 2, PyCubed and Teensy 4.1; bare metal on STM32H753. Listed as planned: GR712RC, GR740, Vorago, VOXL2, HPSC. Check the current list at https://fprime.jpl.nasa.gov/platforms before choosing.

No commercial CubeSat on-board computer is on that list. Using one means a board port (operating system layer, toolchain) and bus drivers for it. Those rest on the vendor's board support package and drivers, which come under the vendor's own terms and usually cannot be published. GenCube generates the device managers above the bus driver interface and nothing below it. On a vendor computer that runs closed bus firmware, treat the computer as a unit behind CSP or a serial link.

## Limits of the core

- Frames up to 320 bytes, 8 arguments per command, 48 values per reply, 96 telemetry channels per unit, 8 queued requests. The constants are at the top of `gencube_dm.hpp`.
- CANopen units and custom framings other than NMEA 0183 are outside the core.
- Lookup conversions and vendor curves leave the value raw.
- Text commands write real numbers with nine significant digits.

Notice: information on vendor terms, licences and export control in this document is not guaranteed and must be checked with the vendor or the authority concerned.

Licence: MIT for the code in this folder.
