// GenCube table-driven device manager core. See gencube_dm.hpp.
// Licence: MIT (GenCube contributors).
#include "gencube_dm.hpp"

#include <cstdio>
#include <cstdlib>
#include <cstring>

namespace gencube_dm {

// ---- checksums ---------------------------------------------------------------

static uint32_t reflect(uint32_t v, int width) {
  uint32_t out = 0;
  for (int k = 0; k < width; k++) { out = (out << 1) | (v & 1u); v >>= 1; }
  return out;
}

static uint32_t crc(const uint8_t* d, size_t n, int width, uint32_t poly, uint32_t init, bool refl, uint32_t xorout) {
  const uint32_t mask = width == 32 ? 0xFFFFFFFFu : ((1u << width) - 1u);
  if (refl) {
    const uint32_t rpoly = reflect(poly, width);
    uint32_t reg = reflect(init, width);
    for (size_t i = 0; i < n; i++) {
      reg ^= d[i];
      for (int k = 0; k < 8; k++) reg = (reg & 1u) ? (reg >> 1) ^ rpoly : reg >> 1;
    }
    return (reg ^ xorout) & mask;
  }
  uint32_t reg = init;
  const uint32_t top = 1u << (width - 1);
  for (size_t i = 0; i < n; i++) {
    reg ^= static_cast<uint32_t>(d[i]) << (width - 8);
    for (int k = 0; k < 8; k++) reg = (reg & top) ? ((reg << 1) ^ poly) & mask : (reg << 1) & mask;
  }
  return (reg ^ xorout) & mask;
}

uint32_t checksum(Checksum rule, const uint8_t* d, size_t n) {
  switch (rule) {
    case CK_SUM8: { uint32_t s = 0; for (size_t i = 0; i < n; i++) s += d[i]; return s & 0xFFu; }
    case CK_XOR8:
    case CK_NMEA_XOR: { uint32_t s = 0; for (size_t i = 0; i < n; i++) s ^= d[i]; return s; }
    case CK_CRC8: return crc(d, n, 8, 0x07, 0x00, false, 0x00);
    case CK_CRC16_CCITT_FALSE: return crc(d, n, 16, 0x1021, 0xFFFF, false, 0);
    case CK_CRC16_XMODEM: return crc(d, n, 16, 0x1021, 0x0000, false, 0);
    case CK_CRC16_MCRF4XX: return crc(d, n, 16, 0x1021, 0xFFFF, true, 0);
    case CK_CRC16_X25: return crc(d, n, 16, 0x1021, 0xFFFF, true, 0xFFFF);
    case CK_CRC32: return crc(d, n, 32, 0x04C11DB7u, 0xFFFFFFFFu, true, 0xFFFFFFFFu);
    case CK_CRC32C: return crc(d, n, 32, 0x1EDC6F41u, 0xFFFFFFFFu, true, 0xFFFFFFFFu);
    case CK_FLETCHER8: { uint32_t a = 0, b = 0; for (size_t i = 0; i < n; i++) { a = (a + d[i]) & 0xFFu; b = (b + a) & 0xFFu; } return (a << 8) | b; }
    default: return 0;
  }
}

size_t checksum_size(Checksum rule) {
  switch (rule) {
    case CK_NONE: return 0;
    case CK_SUM8: case CK_XOR8: case CK_CRC8: case CK_NMEA_XOR: return 1;
    case CK_CRC32: case CK_CRC32C: return 4;
    default: return 2;
  }
}

static void put_sum(Checksum rule, const uint8_t* d, size_t n, bool le, uint8_t* out) {
  const size_t k = checksum_size(rule);
  const uint32_t v = checksum(rule, d, n);
  if (rule == CK_FLETCHER8) le = false;
  for (size_t i = 0; i < k; i++) out[i] = static_cast<uint8_t>(v >> (8 * (le ? i : k - 1 - i)));
}

static bool sum_ok(Checksum rule, const uint8_t* d, size_t n, bool le, const uint8_t* got) {
  uint8_t want[4];
  put_sum(rule, d, n, le, want);
  return std::memcmp(want, got, checksum_size(rule)) == 0;
}

// ---- field packing -------------------------------------------------------------

static bool is_float_type(FieldType t) { return t == T_F32 || t == T_F64 || t == T_FLOAT; }
static bool is_signed_type(FieldType t) { return t == T_I8 || t == T_I16 || t == T_I24 || t == T_I32 || t == T_I64; }

size_t value_count(const FieldDef* f, uint8_t n) {
  size_t total = 0;
  for (uint8_t i = 0; i < n; i++) total += (f[i].type == T_BYTES || f[i].type == T_STRING) ? 1 : f[i].count;
  return total;
}

static void put_int(uint8_t* out, uint64_t v, size_t size, bool le) {
  for (size_t i = 0; i < size; i++) out[i] = static_cast<uint8_t>(v >> (8 * (le ? i : size - 1 - i)));
}

static uint64_t get_int(const uint8_t* in, size_t size, bool le) {
  uint64_t v = 0;
  for (size_t i = 0; i < size; i++) v |= static_cast<uint64_t>(in[i]) << (8 * (le ? i : size - 1 - i));
  return v;
}

static int64_t round_i(double f) { return static_cast<int64_t>(f < 0 ? f - 0.5 : f + 0.5); }

// Packs binary arguments at their offsets. Returns the block length, or SIZE_MAX on overflow.
static size_t pack_fields(const FieldDef* f, uint8_t n, const Value* v, bool le, uint8_t* out, size_t cap) {
  size_t len = 0, vi = 0;
  for (uint8_t i = 0; i < n; i++) {  // extent first, so the block starts zeroed
    size_t end = f[i].offset;
    if (f[i].bit_first >= 0) end += f[i].word_size;
    else if (f[i].type == T_BYTES || f[i].type == T_STRING) end += f[i].size ? f[i].size : v[vi].len;
    else end += static_cast<size_t>(f[i].size) * f[i].count;
    vi += (f[i].type == T_BYTES || f[i].type == T_STRING) ? 1 : f[i].count;
    if (end > len) len = end;
  }
  if (len > cap) return static_cast<size_t>(-1);
  std::memset(out, 0, len);
  vi = 0;
  for (uint8_t i = 0; i < n; i++) {
    const FieldDef& d = f[i];
    if (d.bit_first >= 0) { vi += 1; continue; }
    if (d.type == T_BYTES || d.type == T_STRING) {
      const size_t want = d.size ? d.size : v[vi].len;
      const size_t have = v[vi].len < want ? v[vi].len : want;
      if (v[vi].p && have) std::memcpy(out + d.offset, v[vi].p, have);
      vi += 1;
      continue;
    }
    for (uint16_t k = 0; k < d.count; k++, vi++) {
      uint8_t* at = out + d.offset + static_cast<size_t>(k) * d.size;
      if (d.type == T_F32) { float x = static_cast<float>(v[vi].f); uint32_t u; std::memcpy(&u, &x, 4); put_int(at, u, 4, le); }
      else if (d.type == T_F64) { double x = v[vi].f; uint64_t u; std::memcpy(&u, &x, 8); put_int(at, u, 8, le); }
      else put_int(at, static_cast<uint64_t>(v[vi].i), d.size, le);
    }
  }
  vi = 0;
  for (uint8_t i = 0; i < n; i++) {  // bit fields last: they patch the word they sit in
    const FieldDef& d = f[i];
    if (d.bit_first >= 0) {
      uint64_t word = get_int(out + d.offset, d.word_size, le);
      const uint64_t mask = ((1ull << (d.bit_last - d.bit_first + 1)) - 1ull) << d.bit_first;
      word = (word & ~mask) | ((static_cast<uint64_t>(v[vi].i) << d.bit_first) & mask);
      put_int(out + d.offset, word, d.word_size, le);
    }
    vi += (d.type == T_BYTES || d.type == T_STRING) ? 1 : d.count;
  }
  return len;
}

double convert(const FieldDef& d, double raw) {
  if (d.conv != CONV_POLYNOMIAL || d.ncoeff == 0) return raw;
  double out = 0.0, p = 1.0;
  for (uint8_t k = 0; k < d.ncoeff; k++) { out += d.coeff[k] * p; p *= raw; }
  return out;
}

static Status unpack_fields(const FieldDef* f, uint8_t n, const uint8_t* in, size_t len, bool le, Value* raw, double* eng, size_t cap) {
  size_t vi = 0;
  for (uint8_t i = 0; i < n; i++) {
    const FieldDef& d = f[i];
    const size_t need = (d.type == T_BYTES || d.type == T_STRING) ? 1 : d.count;
    if (vi + need > cap) return ST_OVERFLOW;
    if (d.bit_first >= 0) {
      if (static_cast<size_t>(d.offset) + d.word_size > len) return ST_SHORT;
      const uint64_t word = get_int(in + d.offset, d.word_size, le);
      raw[vi].i = static_cast<int64_t>((word >> d.bit_first) & ((1ull << (d.bit_last - d.bit_first + 1)) - 1ull));
      raw[vi].f = static_cast<double>(raw[vi].i); raw[vi].p = nullptr; raw[vi].len = 0;
      eng[vi] = convert(d, raw[vi].f);
      vi++;
      continue;
    }
    if (d.type == T_BYTES || d.type == T_STRING) {
      const size_t size = d.size ? d.size : (len > d.offset ? len - d.offset : 0);
      if (static_cast<size_t>(d.offset) + size > len) return ST_SHORT;
      raw[vi].p = in + d.offset; raw[vi].len = static_cast<uint16_t>(size); raw[vi].i = 0; raw[vi].f = 0; eng[vi] = 0;
      vi++;
      continue;
    }
    if (static_cast<size_t>(d.offset) + static_cast<size_t>(d.size) * d.count > len) return ST_SHORT;
    for (uint16_t k = 0; k < d.count; k++, vi++) {
      const uint8_t* at = in + d.offset + static_cast<size_t>(k) * d.size;
      raw[vi].p = nullptr; raw[vi].len = 0;
      if (d.type == T_F32) { uint32_t u = static_cast<uint32_t>(get_int(at, 4, le)); float x; std::memcpy(&x, &u, 4); raw[vi].f = x; raw[vi].i = round_i(x); }
      else if (d.type == T_F64) { uint64_t u = get_int(at, 8, le); double x; std::memcpy(&x, &u, 8); raw[vi].f = x; raw[vi].i = round_i(x); }
      else {
        uint64_t u = get_int(at, d.size, le);
        int64_t s = static_cast<int64_t>(u);
        if (is_signed_type(d.type) && d.size < 8 && (u & (1ull << (8 * d.size - 1)))) s = static_cast<int64_t>(u) - (1ll << (8 * d.size));
        raw[vi].i = s; raw[vi].f = static_cast<double>(s);
      }
      eng[vi] = convert(d, raw[vi].f);
    }
  }
  return ST_OK;
}

// ---- text ------------------------------------------------------------------------

static size_t put_text(char* out, size_t cap, size_t pos, const char* s, size_t n) {
  if (pos + n > cap) return cap + 1;
  std::memcpy(out + pos, s, n);
  return pos + n;
}

static size_t format_arg(const FieldDef& d, const Value& v, char* out, size_t cap, size_t pos) {
  char tmp[40];
  int n = 0;
  switch (d.type) {
    case T_HEX: n = std::snprintf(tmp, sizeof tmp, "%0*llX", static_cast<int>(d.size ? d.size : 1), static_cast<unsigned long long>(v.i)); break;
    case T_DEC: n = std::snprintf(tmp, sizeof tmp, "%lld", static_cast<long long>(v.i)); break;
    case T_FLOAT: n = std::snprintf(tmp, sizeof tmp, "%.9g", v.f); break;
    default: return put_text(out, cap, pos, reinterpret_cast<const char*>(v.p), v.p ? v.len : 0);
  }
  return put_text(out, cap, pos, tmp, static_cast<size_t>(n));
}

static size_t render(const MessageDef& m, const Value* args, char* out, size_t cap) {
  size_t pos = 0;
  for (uint8_t i = 0; i < m.ntext && pos <= cap; i++) {
    pos = put_text(out, cap, pos, m.text[i].literal, std::strlen(m.text[i].literal));
    if (pos <= cap && m.text[i].arg >= 0) pos = format_arg(m.args[m.text[i].arg], args[m.text[i].arg], out, cap, pos);
  }
  return pos <= cap ? pos : 0;
}

static const char HEXD[] = "0123456789ABCDEF";

static Status parse_text(const UnitDef& u, const FieldDef* f, uint8_t n, const char* text, size_t len, Value* raw, double* eng, size_t cap) {
  const size_t plen = std::strlen(u.framing.reply_prefix);
  if (plen) {
    if (len < plen || std::memcmp(text, u.framing.reply_prefix, plen) != 0) return ST_FORMAT;
    text += plen; len -= plen;
  }
  const size_t slen = std::strlen(u.framing.reply_separator);
  for (uint8_t i = 0; i < n; i++) {
    if (i >= cap) return ST_OVERFLOW;
    const FieldDef& d = f[i];
    const char* tok = text;
    size_t tlen = 0;
    if (slen) {  // token number d.offset
      const char* p = text; const char* end = text + len; uint16_t k = 0;
      for (;;) {
        const char* q = p;
        while (q + slen <= end && std::memcmp(q, u.framing.reply_separator, slen) != 0) q++;
        if (q + slen > end) q = end;
        if (k == d.offset) { tok = p; tlen = static_cast<size_t>(q - p); break; }
        if (q == end) return ST_FORMAT;
        p = q + slen; k++;
      }
    } else {     // fixed-width hexadecimal tokens: the generator stores the character position in word_size
      tok = text + d.word_size; tlen = d.size;
      if (static_cast<size_t>(d.word_size) + d.size > len) return ST_SHORT;
    }
    char tmp[40];
    const size_t c = tlen < sizeof tmp - 1 ? tlen : sizeof tmp - 1;
    std::memcpy(tmp, tok, c); tmp[c] = 0;
    raw[i].p = reinterpret_cast<const uint8_t*>(tok); raw[i].len = static_cast<uint16_t>(tlen);
    char* stop = tmp;
    if (d.type == T_HEX) { raw[i].i = static_cast<int64_t>(std::strtoull(tmp, &stop, 16)); raw[i].f = static_cast<double>(raw[i].i); }
    else if (d.type == T_DEC) { raw[i].i = std::strtoll(tmp, &stop, 10); raw[i].f = static_cast<double>(raw[i].i); }
    else if (d.type == T_FLOAT) { raw[i].f = std::strtod(tmp, &stop); raw[i].i = round_i(raw[i].f); }
    else { raw[i].i = 0; raw[i].f = 0; stop = tmp + c; }
    if (d.type != T_TEXT && c > 0 && *stop != 0) return ST_FORMAT;
    if (d.bit_first >= 0) { raw[i].i = (raw[i].i >> d.bit_first) & ((1ll << (d.bit_last - d.bit_first + 1)) - 1ll); raw[i].f = static_cast<double>(raw[i].i); }
    eng[i] = convert(d, raw[i].f);
  }
  return ST_OK;
}

// ---- framing -----------------------------------------------------------------------

static size_t id_len(const UnitDef& u, size_t code_len) {
  switch (u.framing.style) {
    case FR_SLIP_CRC16: case FR_ESC_1F: case FR_CSP: return 1;
    case FR_UBX: return 2;
    case FR_SYNC_LEN_CRC32:
      for (uint8_t i = 0; i < u.framing.nheader; i++) if (u.framing.header[i].role == HDR_ID) return u.framing.header[i].size;
      return 0;
    default: return code_len;
  }
}

static bool is_text(const UnitDef& u) { return u.family == FAM_ASCII; }

static size_t frame_text(const UnitDef& u, const char* text, size_t n, uint8_t* out, size_t cap) {
  const FramingDef& fr = u.framing;
  const uint8_t* t = reinterpret_cast<const uint8_t*>(text);
  char sum[12];
  size_t pos = 0;
  switch (fr.style) {
    case FR_ASCII_LINE_CRC32: {
      const size_t tl = std::strlen(fr.terminator);
      if (n + 9 + tl > cap) return 0;
      std::memcpy(out, text, n); pos = n;
      std::snprintf(sum, sizeof sum, " %08lX", static_cast<unsigned long>(checksum(CK_CRC32, t, n)));
      std::memcpy(out + pos, sum, 9); pos += 9;
      std::memcpy(out + pos, fr.terminator, tl); return pos + tl;
    }
    case FR_ASCII_BRACKET_CRC16: {
      if (n + 7 > cap) return 0;
      out[pos++] = '<'; std::memcpy(out + pos, text, n); pos += n;
      std::snprintf(sum, sizeof sum, ":%04lX>", static_cast<unsigned long>(checksum(CK_CRC16_XMODEM, t, n)));
      std::memcpy(out + pos, sum, 6); return pos + 6;
    }
    case FR_NMEA: {
      if (n + 6 > cap) return 0;
      out[pos++] = '$'; std::memcpy(out + pos, text, n); pos += n;
      const uint32_t x = checksum(CK_NMEA_XOR, t, n);
      out[pos++] = '*'; out[pos++] = static_cast<uint8_t>(HEXD[(x >> 4) & 15]); out[pos++] = static_cast<uint8_t>(HEXD[x & 15]); out[pos++] = '\r'; out[pos++] = '\n';
      return pos;
    }
    case FR_NONE: {
      const size_t tl = std::strlen(fr.terminator);
      if (n + tl > cap) return 0;
      std::memcpy(out, text, n); std::memcpy(out + n, fr.terminator, tl); return n + tl;
    }
    default: return 0;
  }
}

static size_t frame_binary(const UnitDef& u, const uint8_t* ident, size_t ilen, const uint8_t* payload, size_t plen, uint32_t address, uint8_t* out, size_t cap) {
  const FramingDef& fr = u.framing;
  uint8_t body[MAX_FRAME];
  size_t n = 0, pos = 0;
  switch (fr.style) {
    case FR_NONE: {
      const size_t k = fr.checksum_on != 2 ? checksum_size(fr.checksum) : 0;
      if (ilen + plen + k > cap) return 0;
      std::memcpy(out, ident, ilen); std::memcpy(out + ilen, payload, plen);
      if (k) put_sum(fr.checksum, out, ilen + plen, fr.little_endian, out + ilen + plen);
      return ilen + plen + k;
    }
    case FR_SLIP_CRC16: {
      if (plen + 5 > sizeof body) return 0;
      if (fr.addressed) { body[n++] = static_cast<uint8_t>(fr.dst >= 0 ? fr.dst : address); body[n++] = fr.src; body[n++] = static_cast<uint8_t>(0x80u | (ident[0] & 0x1Fu)); }
      else body[n++] = ident[0] & 0x1Fu;
      std::memcpy(body + n, payload, plen); n += plen;
      put_sum(fr.checksum, body, n, true, body + n); n += 2;
      if (cap < 2) return 0;
      out[pos++] = 0xC0;
      for (size_t i = 0; i < n; i++) {
        if (pos + 3 > cap) return 0;
        if (body[i] == 0xC0) { out[pos++] = 0xDB; out[pos++] = 0xDC; }
        else if (body[i] == 0xDB) { out[pos++] = 0xDB; out[pos++] = 0xDD; }
        else out[pos++] = body[i];
      }
      out[pos++] = 0xC0;
      return pos;
    }
    case FR_ESC_1F: {
      const size_t k = checksum_size(fr.checksum);
      if (1 + plen + k > sizeof body) return 0;
      body[n++] = ident[0]; std::memcpy(body + n, payload, plen); n += plen;
      if (k) { put_sum(fr.checksum, body, n, fr.little_endian, body + n); n += k; }
      if (cap < 4) return 0;
      out[pos++] = fr.esc; out[pos++] = fr.som;
      for (size_t i = 0; i < n; i++) {
        if (pos + 4 > cap) return 0;
        out[pos++] = body[i];
        if (body[i] == fr.esc) out[pos++] = fr.esc;
      }
      out[pos++] = fr.esc; out[pos++] = fr.eom;
      return pos;
    }
    case FR_SYNC_LEN_CRC32: {
      size_t hsize = 0;
      for (uint8_t i = 0; i < fr.nheader; i++) hsize += fr.header[i].size;
      if (fr.sync_len + hsize + plen + 4 > cap) return 0;
      std::memcpy(out, fr.sync, fr.sync_len); pos = fr.sync_len;
      for (uint8_t i = 0; i < fr.nheader; i++) {
        const HeaderField& h = fr.header[i];
        uint64_t v = h.value;
        if (h.role == HDR_ID) v = get_int(ident, h.size, false);
        else if (h.role == HDR_LENGTH) v = plen;
        else if (h.role == HDR_HEADER_LENGTH) v = fr.sync_len + hsize;
        put_int(out + pos, v, h.size, fr.little_endian); pos += h.size;
      }
      std::memcpy(out + pos, payload, plen); pos += plen;
      put_sum(fr.checksum, out, pos, true, out + pos);
      return pos + 4;
    }
    case FR_UBX: {
      if (plen + 8 > cap) return 0;
      out[0] = 0xB5; out[1] = 0x62; out[2] = ident[0]; out[3] = ident[1];
      out[4] = static_cast<uint8_t>(plen & 0xFF); out[5] = static_cast<uint8_t>(plen >> 8);
      std::memcpy(out + 6, payload, plen);
      put_sum(CK_FLETCHER8, out + 2, plen + 4, false, out + 6 + plen);
      return plen + 8;
    }
    case FR_CSP: {
      const bool with_crc = fr.checksum == CK_CRC32C;
      if (plen + 4 + (with_crc ? 4 : 0) > cap) return 0;
      const uint32_t h = (static_cast<uint32_t>(fr.csp_priority & 3u) << 30) | (static_cast<uint32_t>(fr.csp_src_node & 31u) << 25) | ((address & 31u) << 20) |
                         (static_cast<uint32_t>(ident[0] & 63u) << 14) | (static_cast<uint32_t>(fr.csp_src_port & 63u) << 8) | (with_crc ? 1u : 0u);
      put_int(out, h, 4, false);
      std::memcpy(out + 4, payload, plen);
      if (with_crc) put_sum(CK_CRC32C, payload, plen, false, out + 4 + plen);
      return plen + 4 + (with_crc ? 4 : 0);
    }
    default: return 0;
  }
}

size_t encode_request(const UnitDef& u, const MessageDef& m, bool is_command, const Value* args, uint32_t address, uint8_t* out, size_t cap) {
  if (u.family == FAM_ANALOGUE_DISCRETE || u.family == FAM_CANOPEN || u.framing.style == FR_CUSTOM) return 0;
  if (is_text(u)) {
    char text[MAX_FRAME];
    const size_t n = render(m, args, text, sizeof text);
    if (n == 0 && m.ntext) return 0;
    return frame_text(u, text, n, out, cap);
  }
  uint8_t code[16];
  if (m.code_len > sizeof code) return 0;
  std::memcpy(code, m.code, m.code_len);
  if (!is_command && u.family == FAM_REGISTER_MAP && m.code_len) code[0] |= u.framing.read_flag;
  const size_t il = id_len(u, m.code_len);
  uint8_t payload[MAX_FRAME];
  size_t pl = m.code_len - il;
  std::memcpy(payload, code + il, pl);
  if (is_command && m.nargs) {
    const size_t k = pack_fields(m.args, m.nargs, args, u.framing.little_endian, payload + pl, sizeof payload - pl);
    if (k == static_cast<size_t>(-1)) return 0;
    pl += k;
  }
  return frame_binary(u, code, il, payload, pl, address, out, cap);
}

size_t reply_frame_size(const UnitDef& u, const MessageDef& m, bool is_command) {
  if (is_text(u)) return 0;
  int32_t size = m.reply_len;
  if (size < 0) {
    size = 0;
    for (uint8_t i = 0; i < m.nreply; i++) {
      const FieldDef& d = m.reply[i];
      if ((d.type == T_BYTES || d.type == T_STRING) && d.size == 0) return 0;
      const int32_t end = d.offset + (d.bit_first >= 0 ? d.word_size : d.size * d.count);
      if (end > size) size = end;
    }
    if (m.nreply == 0) return 0;
  }
  (void)is_command;
  switch (u.framing.style) {
    case FR_NONE: return static_cast<size_t>(size) + (u.framing.checksum_on != 1 ? checksum_size(u.framing.checksum) : 0);
    case FR_CSP: return static_cast<size_t>(size) + 4 + (u.framing.checksum == CK_CRC32C ? 4 : 0);
    case FR_UBX: return static_cast<size_t>(size) + 8;
    case FR_SYNC_LEN_CRC32: { size_t h = u.framing.sync_len + 4; for (uint8_t i = 0; i < u.framing.nheader; i++) h += u.framing.header[i].size; return static_cast<size_t>(size) + h; }
    default: return 0;
  }
}

// Removes the frame around a reply. ident/payload point into scratch (or into frame).
static Status unframe(const UnitDef& u, const uint8_t* frame, size_t n, uint32_t address, uint8_t* scratch, size_t cap,
                      const uint8_t** ident, size_t* ilen, const uint8_t** payload, size_t* plen) {
  const FramingDef& fr = u.framing;
  *ident = frame; *ilen = 0; *payload = frame; *plen = n;
  switch (fr.style) {
    case FR_NONE: {
      if (is_text(u) && !fr.reply_binary) {
        const size_t tl = std::strlen(fr.terminator);
        if (tl && n >= tl && std::memcmp(frame + n - tl, fr.terminator, tl) == 0) *plen = n - tl;
        return ST_OK;
      }
      const size_t k = fr.checksum_on != 1 ? checksum_size(fr.checksum) : 0;
      if (n < k) return ST_SHORT;
      if (k && !sum_ok(fr.checksum, frame, n - k, fr.little_endian, frame + n - k)) return ST_CHECKSUM;
      *plen = n - k;
      return ST_OK;
    }
    case FR_SLIP_CRC16: {
      size_t m = 0, i = 0, end = n;
      while (i < end && frame[i] == 0xC0) i++;
      while (end > i && frame[end - 1] == 0xC0) end--;
      for (; i < end; i++) {
        if (m >= cap) return ST_OVERFLOW;
        if (frame[i] == 0xDB) {
          if (++i >= end || (frame[i] != 0xDC && frame[i] != 0xDD)) return ST_FORMAT;
          scratch[m++] = frame[i] == 0xDC ? 0xC0 : 0xDB;
        } else scratch[m++] = frame[i];
      }
      const size_t head = fr.addressed ? 3 : 1;
      if (m < head + 2) return ST_SHORT;
      if (!sum_ok(fr.checksum, scratch, m - 2, true, scratch + m - 2)) return ST_CHECKSUM;
      if (fr.addressed) {
        if (scratch[0] != fr.src) return ST_ADDRESS;
        (void)address;
        const uint8_t mcf = scratch[2];
        scratch[2] = mcf & 0x1Fu;
        *ident = scratch + 2; *ilen = 1; *payload = scratch + 3; *plen = m - 5;
        return (mcf & 0x20u) ? ST_OK : ST_NACK;
      }
      { const uint8_t mcf = scratch[0]; scratch[0] = mcf & 0x1Fu; *ident = scratch; *ilen = 1; *payload = scratch + 1; *plen = m - 3; return (mcf & 0x20u) ? ST_OK : ST_NACK; }
    }
    case FR_ESC_1F: {
      if (n < 5 || frame[0] != fr.esc || frame[1] != fr.som || frame[n - 2] != fr.esc || frame[n - 1] != fr.eom) return ST_FORMAT;
      size_t m = 0;
      for (size_t i = 2; i < n - 2; i++) {
        if (m >= cap) return ST_OVERFLOW;
        if (frame[i] == fr.esc) { if (i + 1 >= n - 2 || frame[i + 1] != fr.esc) return ST_FORMAT; i++; }
        scratch[m++] = frame[i];
      }
      const size_t k = checksum_size(fr.checksum);
      if (m < 1 + k) return ST_SHORT;
      if (k && !sum_ok(fr.checksum, scratch, m - k, fr.little_endian, scratch + m - k)) return ST_CHECKSUM;
      *ident = scratch; *ilen = 1; *payload = scratch + 1; *plen = m - 1 - k;
      return ST_OK;
    }
    case FR_SYNC_LEN_CRC32: {
      size_t hsize = 0;
      for (uint8_t i = 0; i < fr.nheader; i++) hsize += fr.header[i].size;
      if (n < fr.sync_len + hsize + 4 || std::memcmp(frame, fr.sync, fr.sync_len) != 0) return ST_FORMAT;
      if (!sum_ok(fr.checksum, frame, n - 4, true, frame + n - 4)) return ST_CHECKSUM;
      size_t pos = fr.sync_len;
      for (uint8_t i = 0; i < fr.nheader; i++) {
        const HeaderField& h = fr.header[i];
        if (h.role == HDR_ID) { if (h.size > cap) return ST_OVERFLOW; put_int(scratch, get_int(frame + pos, h.size, fr.little_endian), h.size, false); *ident = scratch; *ilen = h.size; }
        else if (h.role == HDR_LENGTH && get_int(frame + pos, h.size, fr.little_endian) != n - fr.sync_len - hsize - 4) return ST_FORMAT;
        pos += h.size;
      }
      *payload = frame + pos; *plen = n - pos - 4;
      return ST_OK;
    }
    case FR_UBX: {
      if (n < 8 || frame[0] != 0xB5 || frame[1] != 0x62) return ST_FORMAT;
      if (!sum_ok(CK_FLETCHER8, frame + 2, n - 4, false, frame + n - 2)) return ST_CHECKSUM;
      if (static_cast<size_t>(frame[4] | (frame[5] << 8)) != n - 8) return ST_FORMAT;
      *ident = frame + 2; *ilen = 2; *payload = frame + 6; *plen = n - 8;
      return ST_OK;
    }
    case FR_CSP: {
      if (n < 4) return ST_SHORT;
      const uint32_t h = static_cast<uint32_t>(get_int(frame, 4, false));
      if (((h >> 20) & 31u) != (fr.csp_src_node & 31u)) return ST_ADDRESS;
      size_t pl = n - 4;
      if (h & 1u) {
        if (pl < 4 || !sum_ok(CK_CRC32C, frame + 4, pl - 4, false, frame + n - 4)) return ST_CHECKSUM;
        pl -= 4;
      }
      if (cap < 1) return ST_OVERFLOW;
      scratch[0] = static_cast<uint8_t>((h >> 8) & 63u);   // source port of the reply: the port that was asked
      *ident = scratch; *ilen = 1; *payload = frame + 4; *plen = pl;
      return ST_OK;
    }
    case FR_ASCII_LINE_CRC32: {
      size_t m = n;
      const size_t tl = std::strlen(fr.terminator);
      if (tl && m >= tl && std::memcmp(frame + m - tl, fr.terminator, tl) == 0) m -= tl;
      if (m < 9 || frame[m - 9] != ' ') return ST_FORMAT;
      char tmp[9]; std::memcpy(tmp, frame + m - 8, 8); tmp[8] = 0;
      char* stop = tmp;
      const unsigned long got = std::strtoul(tmp, &stop, 16);
      if (*stop != 0) return ST_FORMAT;
      if (got != checksum(CK_CRC32, frame, m - 9)) return ST_CHECKSUM;
      *plen = m - 9;
      return ST_OK;
    }
    case FR_ASCII_BRACKET_CRC16: {
      if (n < 7 || frame[0] != '<' || frame[n - 1] != '>' || frame[n - 6] != ':') return ST_FORMAT;
      char tmp[5]; std::memcpy(tmp, frame + n - 5, 4); tmp[4] = 0;
      char* stop = tmp;
      const unsigned long got = std::strtoul(tmp, &stop, 16);
      if (*stop != 0) return ST_FORMAT;
      if (got != checksum(CK_CRC16_XMODEM, frame + 1, n - 7)) return ST_CHECKSUM;
      *payload = frame + 1; *plen = n - 7;
      return ST_OK;
    }
    case FR_NMEA: {
      size_t m = n;
      while (m && (frame[m - 1] == '\r' || frame[m - 1] == '\n')) m--;
      if (m < 4 || frame[0] != '$' || frame[m - 3] != '*') return ST_FORMAT;
      char tmp[3] = {static_cast<char>(frame[m - 2]), static_cast<char>(frame[m - 1]), 0};
      char* stop = tmp;
      const unsigned long got = std::strtoul(tmp, &stop, 16);
      if (*stop != 0) return ST_FORMAT;
      if (got != checksum(CK_NMEA_XOR, frame + 1, m - 4)) return ST_CHECKSUM;
      size_t comma = 1;
      while (comma < m - 3 && frame[comma] != ',') comma++;
      *ident = frame + 1; *ilen = comma - 1;
      *payload = frame + (comma < m - 3 ? comma + 1 : comma); *plen = (m - 3) - (comma < m - 3 ? comma + 1 : comma);
      return ST_OK;
    }
    default: return ST_UNSUPPORTED;
  }
}

static bool ident_matches(const UnitDef& u, const MessageDef& m, const uint8_t* ident, size_t ilen) {
  if (u.framing.style == FR_NMEA) return m.ntext && std::strlen(m.text[0].literal) == ilen && std::memcmp(m.text[0].literal, ident, ilen) == 0;
  if (is_text(u) || u.framing.style == FR_NONE) return true;
  const size_t il = id_len(u, m.code_len);
  if (il != ilen) return false;
  if (u.framing.style == FR_SLIP_CRC16) return (m.code[0] & 0x1Fu) == ident[0];
  return std::memcmp(m.code, ident, il) == 0;
}

static Status parse_payload(const UnitDef& u, const MessageDef& m, const uint8_t* payload, size_t plen, Value* raw, double* eng, size_t cap) {
  if (m.nreply == 0) return ST_OK;
  if (is_text(u) && !u.framing.reply_binary) return parse_text(u, m.reply, m.nreply, reinterpret_cast<const char*>(payload), plen, raw, eng, cap);
  if (m.reply_len >= 0 && plen < static_cast<size_t>(m.reply_len)) return ST_SHORT;
  return unpack_fields(m.reply, m.nreply, payload, plen, u.framing.little_endian, raw, eng, cap);
}

Status decode_reply(const UnitDef& u, const MessageDef& m, bool is_command, const uint8_t* frame, size_t n, uint32_t address, Value* raw, double* eng, size_t cap) {
  static uint8_t scratch[MAX_FRAME];
  const uint8_t *ident, *payload;
  size_t il, pl;
  (void)is_command;
  const Status st = unframe(u, frame, n, address, scratch, sizeof scratch, &ident, &il, &payload, &pl);
  if (st != ST_OK) return st;
  if (!ident_matches(u, m, ident, il)) return ST_FORMAT;
  return parse_payload(u, m, payload, pl, raw, eng, cap);
}

// ---- stream deframer ----------------------------------------------------------------

void Deframer::push(const uint8_t* data, size_t n) {
  if (n > sizeof m_buf - m_len) { const size_t over = n - (sizeof m_buf - m_len); const size_t d = over < m_len ? over : m_len; drop(d); m_dropped += static_cast<uint32_t>(d); }
  if (n > sizeof m_buf) { data += n - sizeof m_buf; n = sizeof m_buf; }
  std::memcpy(m_buf + m_len, data, n);
  m_len += n;
}

void Deframer::drop(size_t n) {
  if (n >= m_len) { m_len = 0; return; }
  std::memmove(m_buf, m_buf + n, m_len - n);
  m_len -= n;
}

void Deframer::take_all(uint8_t* frame, size_t* n, size_t want) {
  const size_t k = want && want < m_len ? want : m_len;
  std::memcpy(frame, m_buf, k);
  *n = k;
  drop(k);
}

static size_t find(const uint8_t* b, size_t n, size_t from, const uint8_t* pat, size_t plen) {
  if (plen == 0) return n;
  for (size_t i = from; i + plen <= n; i++) if (std::memcmp(b + i, pat, plen) == 0) return i;
  return n;
}

bool Deframer::next(uint8_t* frame, size_t* n, size_t cap) {
  if (!m_unit) return false;
  const FramingDef& fr = m_unit->framing;
  for (;;) {
    size_t start = 0, total = 0;
    switch (fr.style) {
      case FR_NONE:
      case FR_ASCII_LINE_CRC32: {
        const size_t tl = std::strlen(fr.terminator);
        if (tl == 0) return false;
        const size_t pos = find(m_buf, m_len, 0, reinterpret_cast<const uint8_t*>(fr.terminator), tl);
        if (pos == m_len) return false;
        total = pos + tl;
        break;
      }
      case FR_SLIP_CRC16: {
        const uint8_t fend = 0xC0;
        start = find(m_buf, m_len, 0, &fend, 1);
        m_dropped += static_cast<uint32_t>(start); drop(start);
        if (m_len == 0) return false;
        while (m_len > 1 && m_buf[1] == 0xC0) drop(1);
        const size_t end = find(m_buf, m_len, 1, &fend, 1);
        if (end == m_len) return false;
        total = end + 1;
        break;
      }
      case FR_ESC_1F: {
        const uint8_t mark[2] = {fr.esc, fr.som};
        start = find(m_buf, m_len, 0, mark, 2);
        if (start == m_len) { const size_t keep = (m_len && m_buf[m_len - 1] == fr.esc) ? 1 : 0; m_dropped += static_cast<uint32_t>(m_len - keep); drop(m_len - keep); return false; }
        m_dropped += static_cast<uint32_t>(start); drop(start);
        size_t i = 2; bool cut = false;
        while (i + 1 < m_len) {
          if (m_buf[i] == fr.esc) {
            if (m_buf[i + 1] == fr.eom) { total = i + 2; break; }
            if (m_buf[i + 1] == fr.som) { cut = true; break; }
            i += 2;
          } else i++;
        }
        if (cut) { m_dropped += static_cast<uint32_t>(i); drop(i); continue; }
        if (total == 0) return false;
        break;
      }
      case FR_SYNC_LEN_CRC32: {
        start = find(m_buf, m_len, 0, fr.sync, fr.sync_len);
        if (start == m_len) { const size_t keep = m_len < static_cast<size_t>(fr.sync_len - 1) ? m_len : static_cast<size_t>(fr.sync_len - 1); m_dropped += static_cast<uint32_t>(m_len - keep); drop(m_len - keep); return false; }
        m_dropped += static_cast<uint32_t>(start); drop(start);
        size_t hsize = 0, lpos = 0, lsize = 0, pos = fr.sync_len;
        for (uint8_t k = 0; k < fr.nheader; k++) { if (fr.header[k].role == HDR_LENGTH) { lpos = pos; lsize = fr.header[k].size; } pos += fr.header[k].size; hsize += fr.header[k].size; }
        const size_t head = fr.sync_len + hsize;
        const size_t length = m_len >= head ? static_cast<size_t>(get_int(m_buf + lpos, lsize, fr.little_endian)) : 0;
        if (m_len >= head && (lsize == 0 || length > 4096)) { m_dropped++; drop(1); continue; }
        total = head + length + 4;
        if (m_len < head || m_len < total) {
          // a false sync must not hold back a whole frame behind it
          size_t later = 0;
          for (size_t pos = find(m_buf, m_len, 1, fr.sync, fr.sync_len); pos < m_len; pos = find(m_buf, m_len, pos + 1, fr.sync, fr.sync_len)) {
            if (m_len < pos + head) continue;
            const size_t l2 = static_cast<size_t>(get_int(m_buf + pos + (lpos), lsize, fr.little_endian));
            if (l2 > 4096) continue;
            const size_t t2 = head + l2 + 4;
            if (m_len >= pos + t2 && sum_ok(fr.checksum, m_buf + pos, t2 - 4, true, m_buf + pos + t2 - 4)) { later = pos; break; }
          }
          if (later) { m_dropped += static_cast<uint32_t>(later); drop(later); total = 0; continue; }
          return false;
        }
        if (!sum_ok(fr.checksum, m_buf, total - 4, true, m_buf + total - 4)) { m_dropped++; drop(1); continue; }
        break;
      }
      case FR_UBX: {
        const uint8_t sync[2] = {0xB5, 0x62};
        start = find(m_buf, m_len, 0, sync, 2);
        if (start == m_len) { const size_t keep = (m_len && m_buf[m_len - 1] == 0xB5) ? 1 : 0; m_dropped += static_cast<uint32_t>(m_len - keep); drop(m_len - keep); return false; }
        m_dropped += static_cast<uint32_t>(start); drop(start);
        total = m_len >= 6 ? 8 + static_cast<size_t>(m_buf[4] | (m_buf[5] << 8)) : 0;
        if (m_len < 6 || m_len < total) {
          // a false sync must not hold back a whole frame behind it
          size_t later = 0;
          for (size_t pos = find(m_buf, m_len, 1, sync, 2); pos < m_len; pos = find(m_buf, m_len, pos + 1, sync, 2)) {
            if (m_len < pos + 6) continue;
            const size_t t2 = 8 + static_cast<size_t>(m_buf[pos + 4] | (m_buf[pos + 5] << 8));
            if (m_len >= pos + t2 && sum_ok(CK_FLETCHER8, m_buf + pos + 2, t2 - 4, false, m_buf + pos + t2 - 2)) { later = pos; break; }
          }
          if (later) { m_dropped += static_cast<uint32_t>(later); drop(later); total = 0; continue; }
          return false;
        }
        if (!sum_ok(CK_FLETCHER8, m_buf + 2, total - 4, false, m_buf + total - 2)) { m_dropped++; drop(1); continue; }
        break;
      }
      case FR_ASCII_BRACKET_CRC16:
      case FR_NMEA: {
        const uint8_t open = fr.style == FR_NMEA ? '$' : '<';
        const uint8_t close = fr.style == FR_NMEA ? '\n' : '>';
        start = find(m_buf, m_len, 0, &open, 1);
        m_dropped += static_cast<uint32_t>(start); drop(start);
        if (m_len == 0) return false;
        const size_t end = find(m_buf, m_len, 0, &close, 1);
        if (end == m_len) return false;
        const size_t again = find(m_buf, end, 1, &open, 1);
        if (again < end) { m_dropped += static_cast<uint32_t>(again); drop(again); continue; }
        total = end + 1;
        break;
      }
      default: return false;
    }
    if (total > cap) { m_dropped += static_cast<uint32_t>(total); drop(total); continue; }
    std::memcpy(frame, m_buf, total);
    *n = total;
    drop(total);
    return true;
  }
}

// ---- state machine -------------------------------------------------------------------

Core::Core() : m_unit(nullptr), m_bus(nullptr), m_listener(nullptr), m_address(0), m_polling(false), m_qhead(0), m_qcount(0), m_active(false),
               m_phase(PH_IDLE), m_is_command(false), m_index(0), m_frame_len(0), m_attempt(0), m_t_mark(0), m_last_tx(0), m_sent_once(false),
               m_last_error(ST_OK), m_step(0), m_polls(0), m_t_wait(0), m_last_n(0), m_next_kick(0), m_retry_total(0), m_bad_frames(0) {
  std::memset(m_channels, 0, sizeof m_channels);
  std::memset(m_next_poll, 0, sizeof m_next_poll);
  std::memset(&m_current, 0, sizeof m_current);
}

void Core::configure(const UnitDef* unit, BusIf* bus, Listener* listener, uint32_t address) {
  m_unit = unit; m_bus = bus; m_listener = listener; m_address = address;
  m_deframer.reset(unit);
}

bool Core::push(const Request& r) {
  if (m_qcount >= QUEUE_DEPTH) return false;
  m_queue[(m_qhead + m_qcount) % QUEUE_DEPTH] = r;
  m_qcount++;
  return true;
}

static void copy_args(Value* dst, const Value* src, uint8_t n) {
  std::memset(dst, 0, sizeof(Value) * MAX_ARGS);
  for (uint8_t i = 0; i < n && i < MAX_ARGS; i++) dst[i] = src[i];
}

bool Core::command(uint8_t index, const Value* args, uint8_t nargs, uint32_t token) {
  if (!m_unit || index >= m_unit->ncommands || nargs > MAX_ARGS) return false;
  Request r; r.kind = 0; r.index = index; r.nargs = nargs; r.token = token; copy_args(r.args, args, nargs);
  return push(r);
}

bool Core::read(uint8_t index, uint32_t token) {
  if (!m_unit || index >= m_unit->ntelemetry) return false;
  Request r; r.kind = 1; r.index = index; r.nargs = 0; r.token = token; copy_args(r.args, nullptr, 0);
  return push(r);
}

bool Core::pattern(uint8_t index, const Value* args, uint8_t nargs, uint32_t token) {
  if (!m_unit || index >= m_unit->npatterns || nargs > MAX_ARGS) return false;
  Request r; r.kind = 2; r.index = index; r.nargs = nargs; r.token = token; copy_args(r.args, args, nargs);
  return push(r);
}

void Core::start(bool is_command, uint8_t index, const Value* args) {
  m_is_command = is_command; m_index = index; m_attempt = 0; m_last_error = ST_OK;
  copy_args(m_args, args, args ? MAX_ARGS : 0);
  const MessageDef& m = is_command ? m_unit->commands[index] : m_unit->telemetry[index];
  m_frame_len = encode_request(*m_unit, m, is_command, m_args, m_address, m_frame, sizeof m_frame);
  m_phase = PH_GAP;
}

void Core::store(const MessageDef& m, const double* eng, size_t n) {
  size_t vi = 0;
  for (uint8_t i = 0; i < m.nreply; i++) {
    const FieldDef& d = m.reply[i];
    const size_t k = (d.type == T_BYTES || d.type == T_STRING) ? 1 : d.count;
    if (d.channel >= 0) for (size_t e = 0; e < k && vi + e < n; e++) if (static_cast<size_t>(d.channel) + e < MAX_CHANNELS) m_channels[d.channel + e] = eng[vi + e];
    vi += k;
  }
}

Status Core::io_transaction() {
  const MessageDef& m = m_is_command ? m_unit->commands[m_index] : m_unit->telemetry[m_index];
  if (m_is_command) {
    for (uint8_t k = 0; k < m.nio; k++) {
      const uint8_t a = m.nargs ? (k < m.nargs ? k : static_cast<uint8_t>(m.nargs - 1)) : 0;
      const double v = m.nargs ? (is_float_type(m.args[a].type) ? m_args[a].f : static_cast<double>(m_args[a].i)) : 1.0;
      m_bus->io(m.io_kind, m.io_channels[k], true, v);
    }
    return ST_OK;
  }
  uint8_t block[64];
  if (static_cast<size_t>(m.nio) * 2 > sizeof block) return ST_OVERFLOW;
  for (uint8_t k = 0; k < m.nio; k++) put_int(block + 2 * k, static_cast<uint64_t>(m_bus->io(m.io_kind, m.io_channels[k], false, 0.0)), 2, true);
  const Status st = unpack_fields(m.reply, m.nreply, block, static_cast<size_t>(m.nio) * 2, true, m_last_raw, m_last_eng, MAX_VALUES);
  if (st == ST_OK) {
    m_last_n = value_count(m.reply, m.nreply);
    store(m, m_last_eng, m_last_n);
    if (m_listener) m_listener->on_reply(false, m_index, m_last_raw, m_last_eng, m_last_n);
  }
  return st;
}

Status Core::finish_reply(const uint8_t* frame, size_t n) {
  static uint8_t scratch[MAX_FRAME];
  const MessageDef& m = m_is_command ? m_unit->commands[m_index] : m_unit->telemetry[m_index];
  const uint8_t *ident, *payload;
  size_t il, pl;
  Status st = unframe(*m_unit, frame, n, m_address, scratch, sizeof scratch, &ident, &il, &payload, &pl);
  if (st == ST_OK && !ident_matches(*m_unit, m, ident, il)) st = ST_FORMAT;
  if (st == ST_OK) st = parse_payload(*m_unit, m, payload, pl, m_last_raw, m_last_eng, MAX_VALUES);
  if (st == ST_OK) {
    m_last_n = value_count(m.reply, m.nreply);
    if (!m_is_command) store(m, m_last_eng, m_last_n);
    if (m_listener && m.nreply) m_listener->on_reply(m_is_command, m_index, m_last_raw, m_last_eng, m_last_n);
  }
  return st;
}

void Core::pump_stream(uint32_t now_ms) {
  (void)now_ms;
  uint8_t tmp[128];
  for (int rounds = 0; rounds < 4; rounds++) {
    const size_t n = m_bus->read(m_address, tmp, 0, sizeof tmp);
    if (n == 0) break;
    m_deframer.push(tmp, n);
  }
  if (m_phase == PH_WAIT) return;   // the waiting transaction takes the frames
  if (m_phase != PH_IDLE) return;
  static uint8_t frame[MAX_FRAME];
  static uint8_t scratch[MAX_FRAME];
  size_t n = 0;
  while (m_deframer.next(frame, &n, sizeof frame)) {
    const uint8_t *ident, *payload;
    size_t il, pl;
    if (unframe(*m_unit, frame, n, m_address, scratch, sizeof scratch, &ident, &il, &payload, &pl) != ST_OK) { m_bad_frames++; continue; }
    for (uint8_t i = 0; i < m_unit->ntelemetry; i++) {
      const MessageDef& m = m_unit->telemetry[i];
      if (!m.from_stream || !ident_matches(*m_unit, m, ident, il)) continue;
      Value raw[MAX_VALUES]; double eng[MAX_VALUES];
      if (parse_payload(*m_unit, m, payload, pl, raw, eng, MAX_VALUES) == ST_OK) {
        const size_t k = value_count(m.reply, m.nreply);
        store(m, eng, k);
        if (m_listener) m_listener->on_reply(false, i, raw, eng, k);
      } else m_bad_frames++;
      break;
    }
  }
}

Status Core::step_transaction(uint32_t now_ms) {
  const MessageDef& m = m_is_command ? m_unit->commands[m_index] : m_unit->telemetry[m_index];
  const TimingDef& t = m_unit->timing;
  Status err = ST_OK;
  if (m_phase == PH_GAP) {
    if (m_sent_once && now_ms - m_last_tx < t.min_gap_ms) return ST_BUSY;
    if (m_unit->family == FAM_ANALOGUE_DISCRETE) { m_phase = PH_IDLE; return io_transaction(); }
    if (m_frame_len == 0) { m_phase = PH_IDLE; return ST_UNSUPPORTED; }
    if (!m_bus->write(m_address, m_frame, m_frame_len)) { m_phase = PH_IDLE; return ST_BUS; }
    m_last_tx = now_ms; m_sent_once = true;
    if (!m.wants_reply) { m_phase = PH_IDLE; return ST_OK; }
    m_t_mark = now_ms; m_phase = PH_DELAY;
    if (t.reply_delay_ms) return ST_BUSY;
  }
  if (m_phase == PH_DELAY) {
    if (now_ms - m_t_mark < t.reply_delay_ms) return ST_BUSY;
    if (!m_unit->stream) {
      static uint8_t rx[MAX_FRAME];
      const size_t want = reply_frame_size(*m_unit, m, m_is_command);
      const size_t n = m_bus->read(m_address, rx, want, sizeof rx);
      if (n == 0) err = ST_SILENT;
      else if (want && n < want) err = ST_SHORT;
      else err = finish_reply(rx, n);
      if (err == ST_OK) { m_phase = PH_IDLE; return ST_OK; }
      if (err != ST_SILENT) m_bad_frames++;
    } else {
      m_t_mark = now_ms; m_phase = PH_WAIT;
    }
  }
  if (m_phase == PH_WAIT) {
    static uint8_t frame[MAX_FRAME];
    size_t n = 0;
    const bool unframed = m_unit->framing.style == FR_NONE && std::strlen(m_unit->framing.terminator) == 0;
    if (unframed) {
      const size_t want = reply_frame_size(*m_unit, m, m_is_command);
      if (m_deframer.pending() && m_deframer.pending() >= want) {
        m_deframer.take_all(frame, &n, want);
        err = finish_reply(frame, n);
        if (err == ST_OK) { m_phase = PH_IDLE; return ST_OK; }
        m_bad_frames++;
      }
    } else {
      static uint8_t scratch[MAX_FRAME];
      while (err == ST_OK && m_deframer.next(frame, &n, sizeof frame)) {
        const uint8_t *ident, *payload;
        size_t il, pl;
        const Status st = unframe(*m_unit, frame, n, m_address, scratch, sizeof scratch, &ident, &il, &payload, &pl);
        if (st != ST_OK && st != ST_NACK) { m_bad_frames++; err = st; break; }
        if (!ident_matches(*m_unit, m, ident, il)) continue;   // unasked frame while waiting: dropped
        if (st == ST_NACK) { err = ST_NACK; break; }
        err = finish_reply(frame, n);
        if (err == ST_OK) { m_phase = PH_IDLE; return ST_OK; }
        m_bad_frames++;
      }
    }
    if (err == ST_OK) {
      if (now_ms - m_t_mark < (t.timeout_ms ? t.timeout_ms : 100u)) return ST_BUSY;
      err = ST_SILENT;
    }
  }
  if (m_attempt < t.retries) { m_attempt++; m_retry_total++; m_phase = PH_GAP; return ST_BUSY; }
  m_phase = PH_IDLE;
  return err;
}

Status Core::step_pattern(uint32_t now_ms, Status last) {
  const PatternDef& p = m_unit->patterns[m_current.index];
  const bool done = last != ST_BUSY;
  if (done && last != ST_OK) return last;
  switch (p.use) {
    case PAT_POLL_UNTIL_FLAG:
      if (m_step == 0) { start(true, static_cast<uint8_t>(p.first), m_current.args); m_step = 1; return ST_BUSY; }
      if (m_step == 1) { m_polls = 0; m_t_wait = now_ms + p.wait_ms; m_step = 2; return ST_BUSY; }
      if (m_step == 2) { if (static_cast<int32_t>(now_ms - m_t_wait) < 0) return ST_BUSY; start(false, static_cast<uint8_t>(p.second), nullptr); m_step = 3; return ST_BUSY; }
      if (p.field >= 0 && m_last_raw[p.field].i == p.value) return ST_OK;
      if (++m_polls >= p.max_polls) return ST_TIMEOUT;
      m_t_wait = now_ms + p.wait_ms; m_step = 2; return ST_BUSY;
    case PAT_START_WAIT_FETCH:
      if (m_step == 0) { start(true, static_cast<uint8_t>(p.first), m_current.args); m_step = 1; return ST_BUSY; }
      if (m_step == 1) { m_t_wait = now_ms + p.wait_ms; m_step = 2; return ST_BUSY; }
      if (m_step == 2) { if (static_cast<int32_t>(now_ms - m_t_wait) < 0) return ST_BUSY; start(false, static_cast<uint8_t>(p.second), nullptr); m_step = 3; return ST_BUSY; }
      return ST_OK;
    case PAT_READ_MODIFY_WRITE:
      if (m_step == 0) { start(false, static_cast<uint8_t>(p.first), nullptr); m_step = 1; return ST_BUSY; }
      if (m_step == 1) {
        // arguments come in pairs: index of a bit field of the reply, new value
        const MessageDef& m = m_unit->telemetry[p.first];
        uint64_t word = static_cast<uint64_t>(m_last_raw[p.field].i);
        for (uint8_t k = 0; k + 1 < m_current.nargs; k += 2) {
          const int64_t fi = m_current.args[k].i;
          if (fi < 0 || fi >= m.nreply || m.reply[fi].bit_first < 0) return ST_FORMAT;
          const FieldDef& d = m.reply[fi];
          const uint64_t mask = ((1ull << (d.bit_last - d.bit_first + 1)) - 1ull) << d.bit_first;
          word = (word & ~mask) | ((static_cast<uint64_t>(m_current.args[k + 1].i) << d.bit_first) & mask);
        }
        Value v[MAX_ARGS]; std::memset(v, 0, sizeof v); v[0].i = static_cast<int64_t>(word); v[0].f = static_cast<double>(word);
        start(true, static_cast<uint8_t>(p.second), v); m_step = 2; return ST_BUSY;
      }
      return ST_OK;
    case PAT_ARM_THEN_ACT:
      if (m_step == 0) { m_step = 1; if (p.verify >= 0) { start(false, static_cast<uint8_t>(p.verify), nullptr); return ST_BUSY; } }
      if (m_step == 1) { start(true, static_cast<uint8_t>(p.first), nullptr); m_step = 2; return ST_BUSY; }
      if (m_step == 2) { m_step = 3; if (p.verify >= 0 && p.field >= 0) { start(false, static_cast<uint8_t>(p.verify), nullptr); return ST_BUSY; } }
      if (m_step == 3) {
        if (p.verify >= 0 && p.field >= 0 && m_last_raw[p.field].i != 1) return ST_NOT_ARMED;
        start(true, static_cast<uint8_t>(p.second), m_current.args); m_step = 4; return ST_BUSY;
      }
      if (m_step == 4) { m_step = 5; if (p.verify >= 0) { start(false, static_cast<uint8_t>(p.verify), nullptr); return ST_BUSY; } }
      if (m_step == 5) { m_step = 6; if (p.disarm >= 0) { start(true, static_cast<uint8_t>(p.disarm), nullptr); return ST_BUSY; } }
      return ST_OK;
    case PAT_PERIODIC_KICK:
      if (m_step == 0) { start(true, static_cast<uint8_t>(p.first), nullptr); m_step = 1; return ST_BUSY; }
      return ST_OK;
    case PAT_CUSTOM:
      m_step = 1;
      return m_listener ? m_listener->on_custom(p.hook, now_ms) : ST_HOOK_MISSING;
    default:
      return ST_OK;
  }
}

void Core::tick(uint32_t now_ms) {
  if (!m_unit || !m_bus) return;
  if (m_unit->stream) pump_stream(now_ms);
  Status st = ST_BUSY;
  if (m_phase != PH_IDLE) {
    st = step_transaction(now_ms);
    if (st == ST_BUSY) return;
    if (m_active && m_current.kind == 2) st = step_pattern(now_ms, st);
  } else if (m_active) {
    st = step_pattern(now_ms, ST_BUSY);
  } else if (m_qcount) {
    m_current = m_queue[m_qhead];
    m_qhead = static_cast<uint8_t>((m_qhead + 1) % QUEUE_DEPTH); m_qcount--;
    m_active = true; m_step = 0;
    if (m_current.kind == 2) st = step_pattern(now_ms, ST_BUSY);
    else start(m_current.kind == 0, m_current.index, m_current.kind == 0 ? m_current.args : nullptr);
  } else if (m_polling) {
    for (uint8_t i = 0; i < m_unit->npatterns; i++) {
      const PatternDef& p = m_unit->patterns[i];
      if (p.use == PAT_PERIODIC_KICK && p.wait_ms && static_cast<int32_t>(now_ms - m_next_kick) >= 0) { m_next_kick = now_ms + p.wait_ms; pattern(i, nullptr, 0, 0xFFFFFFFFu); break; }
    }
    for (uint8_t i = 0; i < m_unit->ntelemetry && i < 32; i++) {
      const MessageDef& m = m_unit->telemetry[i];
      if (m.period_ms && !m.from_stream && static_cast<int32_t>(now_ms - m_next_poll[i]) >= 0) { m_next_poll[i] = now_ms + m.period_ms; read(i, 0xFFFFFFFFu); }
    }
    return;
  }
  if (st == ST_BUSY) return;
  m_active = false; m_step = 0;
  if (m_listener) m_listener->on_done(m_current.kind, m_current.index, st, m_current.token);
}

}  // namespace gencube_dm
