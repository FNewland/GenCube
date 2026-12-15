# GenCube bus driver interfaces for the transports F Prime has no driver interface for.
# I2C, SPI, GPIO and byte streams (UART, RS-422, RS-485) use the interfaces of Drv/Interfaces.
# The components declared here are models only: their C++ is board work, and on a vendor
# on-board computer it wraps the vendor's driver under the vendor's terms.
module GenCube {

  enum BusStatus : U8 {
    OK = 0 @< Transfer done
    NO_REPLY = 1 @< Nothing came back
    ERROR = 2 @< The driver reported an error
  }

  @ Send one packet and read the reply, on a packet bus (CAN, or CSP over CAN, I2C or serial).
  @ The device manager builds the whole packet, CSP header included.
  port PacketWriteRead(
    address: U32 @< CAN identifier or CSP node
    ref writeBuffer: Fw.Buffer @< Packet to send
    ref readBuffer: Fw.Buffer @< Space for the reply; the driver sets its size
  ) -> GenCube.BusStatus

  @ Read one converter channel
  port AnalogueRead(
    channel: U8 @< Converter channel
    ref counts: U16 @< Converter counts
  ) -> GenCube.BusStatus

  @ Drive one output line: a duty cycle, a level or a pulse
  port LineWrite(
    kind: U8 @< 2 level, 3 duty cycle in percent, 4 pulse in milliseconds, 5 converter output
    channel: U8 @< Line number
    value: F32 @< Level, duty cycle or pulse length
  ) -> GenCube.BusStatus

  @ Read one discrete line
  port LineRead(
    channel: U8 @< Line number
    ref level: U8 @< 0 or 1
  ) -> GenCube.BusStatus

  @ Packet bus driver interface (CAN, CSP)
  interface PacketBus {
    guarded input port packetWriteRead: GenCube.PacketWriteRead
  }

  @ Analogue and discrete line driver interface
  interface AnalogueIo {
    sync input port analogueRead: GenCube.AnalogueRead
    sync input port lineWrite: GenCube.LineWrite
    sync input port lineRead: GenCube.LineRead
  }

  @ Model of a packet bus driver. One instance per CAN bus.
  passive component PacketBusDriver {
    import GenCube.PacketBus
  }

  @ Model of the driver of the computer's converter channels and output lines.
  passive component AnalogueIoDriver {
    import GenCube.AnalogueIo
  }

}
