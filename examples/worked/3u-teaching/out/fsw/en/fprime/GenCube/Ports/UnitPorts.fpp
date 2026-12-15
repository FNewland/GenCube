# GenCube unit ports: what an application component uses to reach any device manager
# through the generic class interface. Hand-written; shared by every generated component.
module GenCube {

  @ Result of a request to a unit. Values match gencube_dm::Status.
  enum UnitStatus : U8 {
    OK = 0 @< Done
    BUSY = 1 @< Accepted and still running
    SILENT = 2 @< No reply in time
    CHECKSUM = 3 @< Reply failed its checksum
    SHORT = 4 @< Reply shorter than stated
    FORMAT = 5 @< Reply not in the expected form
    NACK = 6 @< Unit refused the command
    ADDRESS = 7 @< Frame for another address
    TIMEOUT = 8 @< A polled flag never set
    NOT_ARMED = 9 @< Arming failed; the action was not sent
    HOOK_MISSING = 10 @< A hand-written hook is not supplied
    UNSUPPORTED = 11 @< Outside what the table-driven core covers
    OVERFLOW = 12 @< A buffer or queue is full
    BUS = 13 @< The bus driver reported an error
  }

  @ Ask a unit to run one command of its record. The arguments are packed
  @ as 64-bit values, most significant byte first, in argument order.
  port UnitRequest(
    commandNumber: U8 @< Command number in the unit record, from 0
    ref args: Fw.Buffer @< Packed arguments
  ) -> GenCube.UnitStatus

  @ Engineering value of one telemetry channel, sent by a device manager when it is refreshed
  port UnitValue(
    channel: U16 @< Channel number in the unit record, from 0
    value: F64 @< Engineering value
  )

}
