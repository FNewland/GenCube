// GenCube table-driven device manager core.
//
// Portable C++11 with no dependency on F Prime or on an operating system: no heap, no
// exceptions (snprintf and strtod are the only library calls). A unit is described by a constant UnitDef generated from its
// UnitProtocol record. The Core runs requests, replies and the transaction patterns as a
// state machine driven by tick(). The F Prime device manager component wraps one Core and
// connects BusIf to the bus driver ports.
//
// Licence: MIT (GenCube contributors).
#ifndef GENCUBE_DM_HPP
#define GENCUBE_DM_HPP

#include <cstddef>
#include <cstdint>

namespace gencube_dm {

enum Family : uint8_t { FAM_REGISTER_MAP, FAM_COMMAND_RESPONSE, FAM_ASCII, FAM_CSP, FAM_BINARY_FRAMED, FAM_CANOPEN, FAM_ANALOGUE_DISCRETE };
enum FramingStyle : uint8_t { FR_NONE, FR_SLIP_CRC16, FR_ESC_1F, FR_SYNC_LEN_CRC32, FR_UBX, FR_ASCII_LINE_CRC32, FR_ASCII_BRACKET_CRC16, FR_CSP, FR_NMEA, FR_CUSTOM };
enum Checksum : uint8_t { CK_NONE, CK_SUM8, CK_XOR8, CK_CRC8, CK_CRC16_CCITT_FALSE, CK_CRC16_XMODEM, CK_CRC16_MCRF4XX, CK_CRC16_X25, CK_CRC32, CK_CRC32C, CK_FLETCHER8, CK_NMEA_XOR };
enum FieldType : uint8_t { T_U8, T_I8, T_U16, T_I16, T_U24, T_I24, T_U32, T_I32, T_U64, T_I64, T_F32, T_F64, T_BOOL, T_BYTES, T_STRING, T_HEX, T_DEC, T_FLOAT, T_TEXT };
enum ConvKind : uint8_t { CONV_NONE, CONV_POLYNOMIAL, CONV_LOOKUP, CONV_VENDOR_CURVE };
enum PatternUse : uint8_t { PAT_WRITE_THEN_READ, PAT_POLL_UNTIL_FLAG, PAT_START_WAIT_FETCH, PAT_READ_MODIFY_WRITE, PAT_ARM_THEN_ACT, PAT_PERIODIC_KICK, PAT_STREAM_PARSE, PAT_CUSTOM };
enum IoKind : uint8_t { IO_NONE, IO_ADC, IO_GPIO, IO_PWM, IO_PULSE, IO_DAC };
enum HeaderRole : uint8_t { HDR_CONST, HDR_ID, HDR_LENGTH, HDR_HEADER_LENGTH };

enum Status : uint8_t {
  ST_OK = 0,
  ST_BUSY,           // still running
  ST_SILENT,         // no reply in time
  ST_CHECKSUM,       // reply failed its checksum
  ST_SHORT,          // reply shorter than stated
  ST_FORMAT,         // reply not in the expected form
  ST_NACK,           // unit refused the command
  ST_ADDRESS,        // frame for another address
  ST_TIMEOUT,        // a polled flag never set
  ST_NOT_ARMED,      // arming failed; the action was not sent
  ST_HOOK_MISSING,   // a hand-written hook is not supplied
  ST_UNSUPPORTED,    // outside what the table-driven core covers
  ST_OVERFLOW,       // a buffer or queue is full
  ST_BUS             // the bus driver reported an error
};

const size_t MAX_FRAME = 320;   // largest frame handled, in bytes
const size_t MAX_ARGS = 8;      // arguments per command
const size_t MAX_VALUES = 48;   // values per reply, array elements counted one by one
const size_t QUEUE_DEPTH = 8;   // requests waiting

// A raw value. Integers travel in i, real numbers in f; bytes and text in p and len.
struct Value {
  int64_t i;
  double f;
  const uint8_t* p;
  uint16_t len;
};

struct FieldDef {
  const char* name;
  FieldType type;
  uint16_t offset;     // byte offset in a binary block; token index in a text reply
  uint16_t size;       // bytes per element; digits for T_HEX; 0 when open-ended
  uint16_t count;      // elements (1 for a scalar)
  int8_t bit_first;    // -1 when not a bit field
  int8_t bit_last;
  uint8_t word_size;   // bytes of the word holding a bit field
  ConvKind conv;
  uint8_t ncoeff;
  const double* coeff; // lowest order first
  int16_t channel;     // first telemetry channel of the field, -1 when it has none
};

// A text command is a list of pieces: a literal, then an argument (or -1 for none).
struct TextPiece {
  const char* literal;
  int8_t arg;
};

struct MessageDef {
  const char* name;
  const uint8_t* code;
  uint8_t code_len;
  const TextPiece* text;
  uint8_t ntext;
  const FieldDef* args;
  uint8_t nargs;
  const FieldDef* reply;
  uint8_t nreply;
  int16_t reply_len;     // stated reply length, -1 when not stated
  bool wants_reply;
  bool from_stream;      // telemetry that arrives unasked
  uint32_t period_ms;    // polling period, 0 when not polled
  IoKind io_kind;
  const uint8_t* io_channels;
  uint8_t nio;
};

struct HeaderField {
  HeaderRole role;
  uint8_t size;
  uint32_t value;
};

struct FramingDef {
  FramingStyle style;
  Checksum checksum;
  bool little_endian;
  uint8_t checksum_on;   // 0 both directions, 1 request only, 2 reply only
  uint8_t read_flag;
  const char* terminator;
  const char* reply_separator;
  const char* reply_prefix;
  bool reply_binary;
  bool addressed;
  uint8_t src;
  int16_t dst;           // -1: use the bus address
  uint8_t esc, som, eom;
  const uint8_t* sync;
  uint8_t sync_len;
  const HeaderField* header;
  uint8_t nheader;
  uint8_t csp_src_node, csp_src_port, csp_priority;
  const char* hook;      // name of the framing hook for FR_CUSTOM
};

struct TimingDef {
  uint32_t min_gap_ms;
  uint32_t reply_delay_ms;
  uint32_t timeout_ms;
  uint8_t retries;
};

struct PatternDef {
  PatternUse use;
  int16_t first;       // act, start, read or arm
  int16_t second;      // poll, fetch, write or act
  int16_t verify;      // arm_then_act: telemetry read before and after, -1 for none
  int16_t disarm;      // arm_then_act: command sent afterwards, -1 for none
  int16_t field;       // reply field index: the flag, the word or the armed flag; -1 for none
  int32_t value;       // poll_until_flag: value that means done
  uint32_t wait_ms;    // start_wait_fetch wait; poll period; kick period
  uint16_t max_polls;
  const char* hook;
};

struct UnitDef {
  const char* id;
  Family family;
  bool stream;         // true on UART-class buses
  FramingDef framing;
  TimingDef timing;
  const MessageDef* commands;
  uint8_t ncommands;
  const MessageDef* telemetry;
  uint8_t ntelemetry;
  const PatternDef* patterns;
  uint8_t npatterns;
  uint16_t nchannels;
};

// ---- stateless helpers ------------------------------------------------------

uint32_t checksum(Checksum rule, const uint8_t* data, size_t n);
size_t checksum_size(Checksum rule);

// Number of values a field list yields (array elements counted one by one).
size_t value_count(const FieldDef* fields, uint8_t n);

// Build the frame of a request. Returns its length, or 0 when it cannot be built.
size_t encode_request(const UnitDef& unit, const MessageDef& msg, bool is_command, const Value* args, uint32_t address, uint8_t* out, size_t cap);

// Check a reply frame and slice its fields. raw receives one Value per field element; eng the converted numbers.
Status decode_reply(const UnitDef& unit, const MessageDef& msg, bool is_command, const uint8_t* frame, size_t n, uint32_t address, Value* raw, double* eng, size_t cap);

// Expected length of the reply frame on a datagram bus, 0 when it cannot be known.
size_t reply_frame_size(const UnitDef& unit, const MessageDef& msg, bool is_command);

double convert(const FieldDef& field, double raw);

// Cuts a byte stream into frames. Bytes outside a frame are dropped and counted.
class Deframer {
 public:
  explicit Deframer(const UnitDef* unit = nullptr) : m_unit(unit), m_len(0), m_dropped(0) {}
  void reset(const UnitDef* unit) { m_unit = unit; m_len = 0; m_dropped = 0; }
  void push(const uint8_t* data, size_t n);
  // Takes the next complete frame out of the buffer. Returns false when there is none yet.
  bool next(uint8_t* frame, size_t* n, size_t cap);
  uint32_t dropped() const { return m_dropped; }
  size_t pending() const { return m_len; }
  void take_all(uint8_t* frame, size_t* n, size_t want);

 private:
  void drop(size_t n);
  const UnitDef* m_unit;
  uint8_t m_buf[2 * MAX_FRAME];
  size_t m_len;
  uint32_t m_dropped;
};

// ---- interfaces the owner implements ----------------------------------------------

class BusIf {
 public:
  virtual ~BusIf() {}
  virtual bool write(uint32_t address, const uint8_t* data, size_t n) = 0;
  // Datagram buses: read up to n bytes of the pending reply (n = 0: whatever is there).
  // Stream buses: read what has arrived. Returns the number of bytes read.
  virtual size_t read(uint32_t address, uint8_t* data, size_t n, size_t cap) = 0;
  // Analogue and discrete lines. Returns the value read; for an output the return value is ignored.
  virtual double io(IoKind kind, uint8_t channel, bool is_write, double value) { (void)kind; (void)channel; (void)is_write; (void)value; return 0.0; }
};

class Listener {
 public:
  virtual ~Listener() {}
  // A telemetry item (or a command reply) was received and decoded.
  virtual void on_reply(bool is_command, uint8_t index, const Value* raw, const double* eng, size_t n) { (void)is_command; (void)index; (void)raw; (void)eng; (void)n; }
  // A queued request finished. kind: 0 command, 1 telemetry, 2 pattern.
  virtual void on_done(uint8_t kind, uint8_t index, Status status, uint32_t token) { (void)kind; (void)index; (void)status; (void)token; }
  // HAND-WRITTEN HOOK POINT: a custom pattern. Return ST_OK, ST_BUSY to be called again, or an error.
  virtual Status on_custom(const char* hook, uint32_t now_ms) { (void)hook; (void)now_ms; return ST_HOOK_MISSING; }
};

// ---- the state machine -----------------------------------------------------------------

class Core {
 public:
  Core();
  void configure(const UnitDef* unit, BusIf* bus, Listener* listener, uint32_t address);

  // Queue a request. token comes back in on_done. Returns false when the queue is full.
  bool command(uint8_t index, const Value* args, uint8_t nargs, uint32_t token = 0);
  bool read(uint8_t index, uint32_t token = 0);
  bool pattern(uint8_t index, const Value* args, uint8_t nargs, uint32_t token = 0);

  // Automatic polling of telemetry items by their period, and the watchdog command.
  void enable_polling(bool on) { m_polling = on; }

  // Call at a fixed rate with a millisecond clock.
  void tick(uint32_t now_ms);

  bool idle() const { return m_phase == PH_IDLE && m_qcount == 0 && m_step == 0 && !m_active; }
  const double* channels() const { return m_channels; }
  uint32_t retries() const { return m_retry_total; }
  uint32_t bad_frames() const { return m_bad_frames; }
  uint32_t dropped_bytes() const { return m_deframer.dropped(); }

  static const size_t MAX_CHANNELS = 96;

 private:
  enum Phase : uint8_t { PH_IDLE, PH_GAP, PH_DELAY, PH_WAIT };
  struct Request { uint8_t kind; uint8_t index; uint8_t nargs; uint32_t token; Value args[MAX_ARGS]; };

  void start(bool is_command, uint8_t index, const Value* args);
  Status step_transaction(uint32_t now_ms);
  Status finish_reply(const uint8_t* frame, size_t n);
  Status step_pattern(uint32_t now_ms, Status last);
  Status io_transaction();
  void pump_stream(uint32_t now_ms);
  void store(const MessageDef& msg, const double* eng, size_t n);
  bool push(const Request& r);

  const UnitDef* m_unit;
  BusIf* m_bus;
  Listener* m_listener;
  uint32_t m_address;
  bool m_polling;

  Request m_queue[QUEUE_DEPTH];
  uint8_t m_qhead, m_qcount;
  Request m_current;
  bool m_active;

  // one request and its reply
  Phase m_phase;
  bool m_is_command;
  uint8_t m_index;
  Value m_args[MAX_ARGS];
  uint8_t m_frame[MAX_FRAME];
  size_t m_frame_len;
  uint8_t m_attempt;
  uint32_t m_t_mark, m_last_tx;
  bool m_sent_once;
  Status m_last_error;

  // pattern in progress
  uint8_t m_step;
  uint16_t m_polls;
  uint32_t m_t_wait;
  Value m_last_raw[MAX_VALUES];
  double m_last_eng[MAX_VALUES];
  size_t m_last_n;

  Deframer m_deframer;
  double m_channels[MAX_CHANNELS];
  uint32_t m_next_poll[32];
  uint32_t m_next_kick;
  uint32_t m_retry_total, m_bad_frames;
};

}  // namespace gencube_dm

#endif
