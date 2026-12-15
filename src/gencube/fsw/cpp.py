"""C++ tables for the table-driven device manager core (``fsw/lib/gencube_dm``), and golden vectors.

``unit_tables`` turns a UnitProtocol into a constant ``gencube_dm::UnitDef``. ``golden_test``
writes a C++ program that checks the core against the Python reference: request frames, reply
decoding and the bus transcript of every transaction pattern.
"""

from __future__ import annotations

import random
import re
from pathlib import Path
from typing import Any

from . import GENERATOR, codec
from .bus import STREAM_BUSES, VirtualBus
from .engine import ReplyError, Session, UnitSilent, io_spec, pattern_param, pick_transport
from .framing import make_framer
from .model import UnitModel, build_model, pascal, upper_snake
from .records import plain
from .roundtrip import random_raw
from .simrt import UnitSimulator
from .spec import Spec, load_spec

_TYPES = {"u8": "T_U8", "i8": "T_I8", "u16": "T_U16", "i16": "T_I16", "u24": "T_U24", "i24": "T_I24", "u32": "T_U32", "i32": "T_I32",
          "u64": "T_U64", "i64": "T_I64", "f32": "T_F32", "f64": "T_F64", "bool": "T_BOOL", "bytes": "T_BYTES", "string": "T_STRING",
          "hex": "T_HEX", "dec": "T_DEC", "float": "T_FLOAT", "text": "T_TEXT", "bitfield": "T_U32"}
_STYLES = {"none": "FR_NONE", "slip_crc16_ccitt": "FR_SLIP_CRC16", "esc_1f_som_eom": "FR_ESC_1F", "sync_len_crc32": "FR_SYNC_LEN_CRC32",
           "ubx": "FR_UBX", "ascii_line_crc32": "FR_ASCII_LINE_CRC32", "ascii_bracket_crc16_xmodem": "FR_ASCII_BRACKET_CRC16", "csp": "FR_CSP", "custom": "FR_CUSTOM"}
_FAMILIES = {"register_map": "FAM_REGISTER_MAP", "command_response": "FAM_COMMAND_RESPONSE", "ascii": "FAM_ASCII", "csp": "FAM_CSP",
             "binary_framed": "FAM_BINARY_FRAMED", "canopen": "FAM_CANOPEN", "analogue_discrete": "FAM_ANALOGUE_DISCRETE", "unknown": "FAM_COMMAND_RESPONSE"}
_USES = {"write_then_read": "PAT_WRITE_THEN_READ", "poll_until_flag": "PAT_POLL_UNTIL_FLAG", "start_wait_fetch": "PAT_START_WAIT_FETCH",
         "read_modify_write": "PAT_READ_MODIFY_WRITE", "arm_then_act": "PAT_ARM_THEN_ACT", "periodic_kick": "PAT_PERIODIC_KICK",
         "stream_parse": "PAT_STREAM_PARSE", "custom": "PAT_CUSTOM"}
_IO = {"adc": "IO_ADC", "gpio": "IO_GPIO", "pwm": "IO_PWM", "pulse": "IO_PULSE", "dac": "IO_DAC"}


def namespace(protocol_id: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", protocol_id.lower()).strip("_")


def cstr(text: str) -> str:
    out = ""
    for ch in str(text):
        if ch in '\\"':
            out += "\\" + ch
        elif ch == "\r":
            out += "\\r"
        elif ch == "\n":
            out += "\\n"
        elif 32 <= ord(ch) < 127:
            out += ch
        else:
            out += f"\\{ord(ch):03o}"
    return f'"{out}"'


def cpp_supported(protocol, spec: Spec | None = None) -> str | None:
    """None when the C++ core runs the record; otherwise the reason it does not."""
    if str(protocol.family) == "canopen":
        return "CANopen needs an object-dictionary stack; the table-driven core does not include one"
    if str(protocol.family) == "unknown":
        return "the protocol family is unknown"
    if str(protocol.framing.style) == "custom" and protocol.framing.hook != "nmea0183":
        return f"framing hook {protocol.framing.hook} is hand-written"
    return None


def value_index(fields, name: str) -> int:
    """Position of a field's first value in the flat value list of a reply."""
    pos = 0
    for f in fields:
        if f.name == name:
            return pos
        spec = codec.parse_type(f.type or ("bitfield" if f.bits else None))
        pos += spec.count if spec.is_array else 1
    raise KeyError(name)


class _Tables:
    def __init__(self, protocol, model: UnitModel, spec: Spec, transport: str | None):
        self.p, self.model, self.spec = protocol, model, spec
        self.tname, self.transport = pick_transport(protocol, transport)
        self.family = str(protocol.family)
        self.text = self.family == "ascii"
        address = self.transport.address.value if self.transport is not None and self.transport.address is not None else None
        self.framer = None
        if self.family != "analogue_discrete" and cpp_supported(protocol) is None:
            self.framer = make_framer(spec, plain(protocol.framing), address, self.family)
        self.reply_text = self.text and (self.framer is None or self.framer.params.get("reply_format", "text") == "text")
        self.lines: list[str] = []
        self.channel_of = {(c.item, c.field_name): c.number - 1 for c in reversed(model.channels)}
        self.stream_items = set()
        for pat in protocol.patterns:
            if str(pat.use) == "stream_parse":
                self.stream_items.update(x.strip() for x in pat.roles.get("messages", "").split(","))

    def fields(self, name: str, fields, text: bool, item: str | None) -> tuple[str, int]:
        if not fields:
            return "nullptr", 0
        rows = []
        if text:
            slots = codec.text_slots(fields)
            sep = str(self.framer.params.get("reply_separator") or "") if self.framer else ","
            charpos, widths = {}, {}
            for f, i in slots:
                widths[i] = codec.parse_type(f.type or "text").count or 0
            pos = 0
            for i in sorted(widths):
                charpos[i] = pos
                pos += widths[i]
            layout = [(f, i, codec.parse_type(f.type or "text"), None) for f, i in slots]
        else:
            layout = [(s.field, s.offset, s.spec, s) for s in codec.layout(fields)]
        for f, offset, ts, slot in layout:
            conv = f.convert
            kind = conv.kind if conv is not None else "none"
            coeff, ncoeff, ckind = "nullptr", 0, "CONV_NONE"
            if kind in ("linear", "polynomial"):
                cname = f"COEFF_{name}_{upper_snake(f.name)}"
                self.lines.append(f"static const double {cname}[] = {{{', '.join(repr(float(c)) for c in conv.coefficients)}}};")
                coeff, ncoeff, ckind = cname, len(conv.coefficients), "CONV_POLYNOMIAL"
            elif kind == "lookup":
                ckind = "CONV_LOOKUP"
            elif kind == "vendor_curve":
                ckind = "CONV_VENDOR_CURVE"
            bits = f.bits or [-1, -1]
            if text:
                size, count, word = (ts.count or 0), 1, (charpos[offset] if not sep else 0)
            elif slot.bits:
                size, count, word = slot.size, 1, slot.size
            elif ts.base in ("bytes", "string"):
                size, count, word = (ts.count or 0), 1, 0
            else:
                size, count, word = ts.size // (ts.count or 1), (ts.count or 1), 0
            channel = self.channel_of.get((item, f.name), -1) if item else -1
            rows.append(f"  {{{cstr(f.name)}, {_TYPES[ts.base]}, {offset}, {size}, {count}, {bits[0]}, {bits[1]}, {word}, {ckind}, {ncoeff}, {coeff}, {channel}}},")
        self.lines.append(f"static const FieldDef {name}[] = {{")
        self.lines += rows
        self.lines.append("};")
        return name, len(rows)

    def message(self, kind: str, name: str, item) -> str:
        tag = f"{'C' if kind == 'command' else 'T'}_{upper_snake(name)}"
        code = item.code if kind == "command" else item.request
        code_ref, code_len, text_ref, ntext, io_ref, nio, io_kind = "nullptr", 0, "nullptr", 0, "nullptr", 0, "IO_NONE"
        args = item.args if kind == "command" else []
        reply = item.reply if kind == "command" else item.fields
        if self.family == "analogue_discrete":
            k, channels = io_spec(code)
            self.lines.append(f"static const uint8_t IO_{tag}[] = {{{', '.join(str(c) for c in channels)}}};")
            io_ref, nio, io_kind = f"IO_{tag}", len(channels), _IO[k]
        elif isinstance(code, str):
            pieces, pos = [], 0
            names = [a.name for a in args]
            for m in codec._PLACE.finditer(code):
                pieces.append((code[pos: m.start()], names.index(m.group(1))))
                pos = m.end()
            if code[pos:] or not pieces:
                pieces.append((code[pos:], -1))
            self.lines.append(f"static const TextPiece TEXT_{tag}[] = {{{', '.join('{' + cstr(lit) + ', ' + str(arg) + '}' for lit, arg in pieces)}}};")
            text_ref, ntext = f"TEXT_{tag}", len(pieces)
        elif code:
            self.lines.append(f"static const uint8_t CODE_{tag}[] = {{{', '.join(f'0x{int(b):02X}' for b in code)}}};")
            code_ref, code_len = f"CODE_{tag}", len(code)
        a_ref, na = self.fields(f"ARGS_{tag}", args, self.text, None)
        r_ref, nr = self.fields(f"REPLY_{tag}", reply, self.reply_text, name if kind == "telemetry" else None)
        always = bool(getattr(self.framer, "always_replies", False))
        if kind == "command":
            wants = bool(item.reply) or item.reply_len is not None or always
            period, stream = 0, False
        else:
            stream = name in self.stream_items
            wants = True
            period = int(round((item.period_s or 0) * 1000)) if code is not None and not (stream and self.text) else 0
        reply_len = item.reply_len if item.reply_len is not None and not self.reply_text else -1
        return (f"  {{{cstr(name)}, {code_ref}, {code_len}, {text_ref}, {ntext}, {a_ref}, {na}, {r_ref}, {nr}, {reply_len}, "
                f"{str(wants).lower()}, {str(stream).lower()}, {period}u, {io_kind}, {io_ref}, {nio}}},")

    def build(self) -> tuple[str, str]:
        p = self.p
        ns = namespace(p.id)
        cmd_names, tm_names = list(p.commands), list(p.telemetry)
        cmds = [self.message("command", n, c) for n, c in p.commands.items()]
        tms = [self.message("telemetry", n, tm) for n, tm in p.telemetry.items()]
        if cmds:
            self.lines += ["static const MessageDef COMMANDS[] = {"] + cmds + ["};"]
        if tms:
            self.lines += ["static const MessageDef TELEMETRY[] = {"] + tms + ["};"]
        pats = []
        has_kick = False
        for pat in p.patterns:
            use, r = str(pat.use), pat.roles
            par = lambda n: pattern_param(self.spec, use, r, n)
            first = second = verify = disarm = fld = -1
            value, wait, polls, hook = 0, 0, 0, "nullptr"
            if use == "poll_until_flag":
                first, second = cmd_names.index(r["act"]), tm_names.index(r["poll"])
                fld, value = value_index(p.telemetry[r["poll"]].fields, r["flag"]), int(par("flag_value"))
                wait, polls = int(par("poll_period_ms")), int(par("max_polls"))
            elif use == "start_wait_fetch":
                first, second, wait = cmd_names.index(r["start"]), tm_names.index(r["fetch"]), int(par("wait_ms"))
            elif use == "read_modify_write":
                first, second = tm_names.index(r["read"]), cmd_names.index(r["write"])
                fld = value_index(p.telemetry[r["read"]].fields, r["word"])
            elif use == "arm_then_act":
                first, second = cmd_names.index(r["arm"]), cmd_names.index(r["act"])
                verify = tm_names.index(r["verify"]) if r.get("verify") else -1
                disarm = cmd_names.index(r["disarm"]) if r.get("disarm") else -1
                fld = value_index(p.telemetry[r["verify"]].fields, r["armed_flag"]) if r.get("verify") and r.get("armed_flag") else -1
            elif use == "periodic_kick":
                first = cmd_names.index(r["kick"])
                period = par("period_s")
                if period is None and p.timing.watchdog_period_s:
                    period = p.timing.watchdog_period_s / 3.0
                wait = int(round((period or 0) * 1000))
                has_kick = True
            elif use == "custom":
                hook = cstr(pat.hook or "")
            pats.append(f"  {{{_USES[use]}, {first}, {second}, {verify}, {disarm}, {fld}, {value}, {wait}u, {polls}, {hook}}},")
        if not has_kick and p.timing.watchdog_command and p.timing.watchdog_period_s:
            pats.append(f"  {{PAT_PERIODIC_KICK, {cmd_names.index(p.timing.watchdog_command)}, -1, -1, -1, -1, 0, {int(round(p.timing.watchdog_period_s * 1000 / 3))}u, 0, nullptr}},")
        if pats:
            self.lines += ["static const PatternDef PATTERNS[] = {"] + pats + ["};"]
        fr = p.framing
        params = dict(self.framer.params) if self.framer else {}
        style = _STYLES[str(fr.style)]
        if str(fr.style) == "custom" and fr.hook == "nmea0183":
            style = "FR_NMEA"
        checksum = (self.framer.checksum if self.framer else (fr.checksum or "none"))
        sync_ref, nsync, hdr_ref, nhdr = "nullptr", 0, "nullptr", 0
        if str(fr.style) == "sync_len_crc32":
            self.lines.append(f"static const uint8_t SYNC[] = {{{', '.join(f'0x{int(b):02X}' for b in params['sync'])}}};")
            roles = {"const": "HDR_CONST", "id": "HDR_ID", "length": "HDR_LENGTH", "header_length": "HDR_HEADER_LENGTH"}
            rows = ", ".join(f"{{{roles[h.get('role', 'const')]}, {codec.parse_type(h['type']).size}, {int(h.get('value') or 0)}u}}" for h in params["header"])
            self.lines.append(f"static const HeaderField HEADER[] = {{{rows}}};")
            sync_ref, nsync, hdr_ref, nhdr = "SYNC", len(params["sync"]), "HEADER", len(params["header"])
        on = {"both": 0, "request": 1, "reply": 2}[params.get("checksum_on") or "both"]
        dst = params.get("dst")
        bus = str(self.transport.bus) if self.transport is not None else "i2c"
        t = p.timing
        unit = f"""const UnitDef UNIT = {{
  {cstr(p.id)}, {_FAMILIES[self.family]}, {str(bus in STREAM_BUSES).lower()},
  {{{style}, CK_{checksum.upper()}, {str((fr.endian or 'little') == 'little').lower()}, {on}, {int(params.get('read_flag') or 0)},
   {cstr(params.get('terminator') or '')}, {cstr(params.get('reply_separator') or '')}, {cstr(params.get('reply_prefix') or '')},
   {str(params.get('reply_format', 'text') == 'binary').lower()}, {str(bool(params.get('addressed', True))).lower()}, {int(params.get('src') or 0)}, {-1 if dst is None else int(dst)},
   {int(params.get('esc') or 0x1F)}, {int(params.get('som') or 0x7F)}, {int(params.get('eom') or 0xFF)}, {sync_ref}, {nsync}, {hdr_ref}, {nhdr},
   {int(params.get('src_node') or 1)}, {int(params.get('src_port') or 18)}, {int(params.get('priority') or 2)}, {cstr(fr.hook) if fr.hook else 'nullptr'}}},
  {{{int(t.min_gap_ms or 0)}u, {int(t.reply_delay_ms or 0)}u, {int(t.timeout_ms or 100)}u, {int(t.retries or 0)}}},
  {'COMMANDS' if cmds else 'nullptr'}, {len(cmds)}, {'TELEMETRY' if tms else 'nullptr'}, {len(tms)}, {'PATTERNS' if pats else 'nullptr'}, {len(pats)}, {len(self.model.channels)}
}};"""
        head = f"// Generated by {GENERATOR} from UnitProtocol record {p.id} (transport {self.tname}). Do not edit; change the record and generate again.\n"
        guard = f"GENCUBE_UNIT_{ns.upper()}_TABLES_HPP"
        enums = []
        if cmd_names:
            enums.append("enum Command : uint8_t { " + ", ".join(f"CMD_{upper_snake(n)}" for n in cmd_names) + " };")
        if tm_names:
            enums.append("enum Telemetry : uint8_t { " + ", ".join(f"TLM_{upper_snake(n)}" for n in tm_names) + " };")
        if self.model.channels:
            enums.append("enum Channel : uint16_t { " + ", ".join(f"CH_{upper_snake(c.name)}" for c in self.model.channels) + " };")
        hpp = (f"{head}#ifndef {guard}\n#define {guard}\n\n#include \"gencube_dm.hpp\"\n\nnamespace gencube_units {{\nnamespace {ns} {{\n\n"
               + "\n".join(enums) + f"\n\nextern const gencube_dm::UnitDef UNIT;\n\n}}  // namespace {ns}\n}}  // namespace gencube_units\n\n#endif\n")
        cpp = (f"{head}#include \"{ns}_tables.hpp\"\n\nnamespace gencube_units {{\nnamespace {ns} {{\n\nusing namespace gencube_dm;\n\n"
               + "\n".join(self.lines) + "\n\n" + unit + f"\n\n}}  // namespace {ns}\n}}  // namespace gencube_units\n")
        return hpp, cpp


def unit_tables(protocol, model: UnitModel | None = None, spec: Spec | None = None, transport: str | None = None) -> tuple[str, str]:
    """(header text, source text) of the constant tables of one unit."""
    spec = spec or load_spec()
    return _Tables(protocol, model or build_model(protocol, spec), spec, transport).build()


def write_tables(protocol, out_dir: str | Path, model: UnitModel | None = None, transport: str | None = None) -> list[Path]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    hpp, cpp = unit_tables(protocol, model, transport=transport)
    ns = namespace(protocol.id)
    (out / f"{ns}_tables.hpp").write_text(hpp, encoding="utf-8")
    (out / f"{ns}_tables.cpp").write_text(cpp, encoding="utf-8")
    return [out / f"{ns}_tables.hpp", out / f"{ns}_tables.cpp"]


# -- golden vectors ---------------------------------------------------------------

def _bytes(data: bytes) -> str:
    return "{" + ", ".join(f"0x{b:02X}" for b in data) + "}" if data else "{0}"


def _values(fields, raw: dict[str, Any]) -> list[tuple[str, Any]]:
    """Flat (kind, value) list in field order: kind is i, f or p."""
    out = []
    for f in fields:
        spec = codec.parse_type(f.type or ("bitfield" if f.bits else None))
        v = raw.get(f.name)
        if spec.base in ("bytes", "string", "text"):
            out.append(("p", v.encode("ascii") if isinstance(v, str) else bytes(v or b"")))
        elif spec.is_array:
            out += [("f" if spec.base in ("f32", "f64") else "i", x) for x in v]
        else:
            out.append(("f" if spec.base in ("f32", "f64", "float") else "i", v))
    return out


class _Golden:
    def __init__(self) -> None:
        self.decls: list[str] = []
        self.body: list[str] = []
        self.n = 0
        self.counts = {"requests": 0, "replies": 0, "transcripts": 0}

    def values(self, vals: list[tuple[str, Any]]) -> str:
        self.n += 1
        name = f"V{self.n}"
        rows = []
        for kind, v in vals:
            if kind == "p":
                self.n += 1
                self.decls.append(f"static const uint8_t B{self.n}[] = {_bytes(v)};")
                rows.append(f"{{0, 0.0, B{self.n}, {len(v)}}}")
            elif kind == "f":
                rows.append(f"{{0, {float(v)!r}, nullptr, 0}}")
            else:
                rows.append(f"{{{int(v)}LL, {float(int(v))!r}, nullptr, 0}}")
        self.decls.append(f"static const Value {name}[] = {{{', '.join(rows) or '{0, 0.0, nullptr, 0}'}}};")
        return name

    def data(self, data: bytes) -> str:
        self.n += 1
        self.decls.append(f"static const uint8_t D{self.n}[] = {_bytes(data)};")
        return f"D{self.n}"


def _transcript(g: _Golden, log: list[tuple], stream: bool) -> tuple[str, int]:
    rows = []
    for ev in log:
        if ev[0] == "w":
            rows.append(f"{{true, {g.data(ev[2])}, {len(ev[2])}}}")
        elif ev[0] == "r":
            rows.append(f"{{false, {g.data(ev[2])}, {len(ev[2])}}}")
    g.n += 1
    name = f"TR{g.n}"
    g.decls.append(f"static const Event {name}[] = {{{', '.join(rows)}}};")
    return name, len(rows)


def golden_test(protocols: list, out_dir: str | Path, seed: int = 7) -> dict[str, Any]:
    """Write the tables of ``protocols`` and ``golden_test.cpp`` into ``out_dir``. Returns what was written and counted."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    spec = load_spec()
    rng = random.Random(seed)
    g = _Golden()
    sources, skipped = [], {}
    includes = []
    for protocol in protocols:
        reason = cpp_supported(protocol, spec)
        if reason:
            skipped[protocol.id] = reason
            continue
        ns = namespace(protocol.id)
        write_tables(protocol, out)
        sources.append(f"{ns}_tables.cpp")
        includes.append(f'#include "{ns}_tables.hpp"')
        unit = f"gencube_units::{ns}::UNIT"
        family = str(protocol.family)
        sim = UnitSimulator(protocol)
        bus = VirtualBus(sim.bus_kind)
        bus.attach(sim, sim.address)
        ses = Session(protocol, bus)
        addr = int(sim.address or 0)
        cmd_names, tm_names = list(protocol.commands), list(protocol.telemetry)
        stream_items = set()
        for pat in protocol.patterns:
            if str(pat.use) == "stream_parse":
                stream_items.update(x.strip() for x in pat.roles["messages"].split(","))
        g.body.append(f'  // ---- {protocol.id}')
        if family != "analogue_discrete":
            for ci, (name, cmd) in enumerate(protocol.commands.items()):
                raw = {a.name: random_raw(a, rng) for a in cmd.args}
                eng = {a.name: codec.to_eng(a, raw[a.name]) for a in cmd.args}
                frame = ses.request_frame("command", name, eng)
                sent = ses.raw_args(name, eng)
                g.body.append(f'  check_request("{protocol.id}", "{name}", {unit}, {unit}.commands[{ci}], true, {g.values(_values(cmd.args, sent))}, {addr}, {g.data(frame)}, {len(frame)});')
                g.counts["requests"] += 1
            for ti, (name, tm) in enumerate(protocol.telemetry.items()):
                if not tm.fields:
                    continue
                words = [f for f in tm.fields if not f.bits]
                for f in words + [f for f in tm.fields if f.bits]:
                    sim.set_raw(name, f.name, random_raw(f, rng))
                polled = tm.request is not None and not (name in stream_items and family == "ascii")
                bus.log.clear()
                if polled:
                    req = ses.request_frame("telemetry", name)
                    g.body.append(f'  check_request("{protocol.id}", "{name}", {unit}, {unit}.telemetry[{ti}], false, nullptr, {addr}, {g.data(req)}, {len(req)});')
                    g.counts["requests"] += 1
                    ses.read(name)
                else:
                    sim.emit(name)
                    ses.poll_stream()
                reply = b"".join(ev[2] for ev in bus.log if ev[0] == "r")
                raw = ses.raw[name]
                eng = []
                for f in tm.fields:
                    v = codec.to_eng(f, raw[f.name])
                    if isinstance(v, list):
                        eng += [float(x) for x in v]
                    else:
                        eng.append(float(v) if isinstance(v, (int, float)) else 0.0)
                g.n += 1
                ename = f"E{g.n}"
                g.decls.append(f"static const double {ename}[] = {{{', '.join(repr(x) for x in eng) or '0.0'}}};")
                g.body.append(f'  check_reply("{protocol.id}", "{name}", {unit}, {unit}.telemetry[{ti}], {addr}, {g.data(reply)}, {len(reply)}, {g.values(_values(tm.fields, raw))}, {ename}, {len(eng)});')
                g.counts["replies"] += 1
        # transcripts: one telemetry read, one read with a retry, and every pattern
        def fresh():
            s = UnitSimulator(protocol)
            b = VirtualBus(s.bus_kind)
            b.attach(s, s.address)
            return Session(protocol, b), s, b

        def record(kind: int, index: int, vals: list[tuple[str, Any]], run, expect: str, prepare=None) -> None:
            ses2, sim2, bus2 = fresh()
            if prepare:
                prepare(sim2)
            status = expect
            try:
                run(ses2)
            except UnitSilent:
                status = "ST_SILENT"
            except ReplyError as exc:
                status = {"timeout": "ST_TIMEOUT", "not_armed": "ST_NOT_ARMED", "checksum": "ST_CHECKSUM", "nack": "ST_NACK", "short": "ST_SHORT", "format": "ST_FORMAT"}.get(exc.kind, "ST_FORMAT")
            name, count = _transcript(g, bus2.log, sim2.stream)
            g.body.append(f'  check_transcript("{protocol.id}", {unit}, {addr}, {kind}, {index}, {g.values(vals)}, {len(vals)}, {name}, {count}, {status}, {str(sim2.stream).lower()});')
            g.counts["transcripts"] += 1

        polled = [n for n, tm in protocol.telemetry.items() if tm.fields and tm.request is not None and not (n in stream_items and family == "ascii")]
        if polled and family != "analogue_discrete":
            item = polled[0]
            record(1, tm_names.index(item), [], lambda s: s.read(item), "ST_OK")
            if int(protocol.timing.retries or 0) and sim.framer.checksum != "none" and sim.framer.params.get("checksum_on", "both") in ("both", "reply"):
                def once(s2):
                    s2.faults.corrupt, s2.faults.count = True, 1
                record(1, tm_names.index(item), [], lambda s: s.read(item), "ST_OK", once)
            def silent(s2):
                s2.faults.silent = True
            record(1, tm_names.index(item), [], lambda s: s.read(item), "ST_SILENT", silent)
        counts: dict[str, int] = {}
        for pi, pat in enumerate(protocol.patterns):
            use, r = str(pat.use), pat.roles
            k = counts.get(use, 0)
            counts[use] = k + 1
            if use in ("stream_parse", "custom", "write_then_read") or family == "analogue_discrete":
                continue
            if use == "read_modify_write":
                tm = protocol.telemetry[r["read"]]
                bit = next((f for f in tm.fields if f.bits), None)
                if bit is None:
                    continue
                value = random_raw(bit, rng)
                vals = [("i", [f.name for f in tm.fields].index(bit.name)), ("i", value)]
                record(2, pi, vals, lambda s: s.run(use, k, **{bit.name: value}), "ST_OK")
                continue
            role = {"poll_until_flag": "act", "start_wait_fetch": "start", "arm_then_act": "act", "periodic_kick": "kick"}[use]
            cmd = protocol.commands[r[role]]
            raw = {a.name: random_raw(a, rng) for a in cmd.args}
            eng = {a.name: codec.to_eng(a, raw[a.name]) for a in cmd.args}
            sent = _values(cmd.args, {a.name: codec.to_raw(a, eng[a.name]) for a in cmd.args})
            record(2, pi, sent, lambda s: s.run(use, k, **eng), "ST_OK")
            if use == "poll_until_flag":
                def stuck(s2):
                    s2.faults.stuck_flag = True
                record(2, pi, sent, lambda s: s.run(use, k, **eng), "ST_TIMEOUT", stuck)
            if use == "arm_then_act" and r.get("armed_flag"):
                def refuse(s2):
                    s2.on_arm_refused = True
                    s2._roles["arm"] = {}
                record(2, pi, sent, lambda s: s.run(use, k, **eng), "ST_NOT_ARMED", refuse)
    harness = _HARNESS.replace("@INCLUDES@", "\n".join(includes)).replace("@DECLS@", "\n".join(g.decls)).replace("@BODY@", "\n".join(g.body)).replace("@GENERATOR@", GENERATOR)
    (out / "golden_test.cpp").write_text(harness, encoding="utf-8")
    return {"dir": out, "sources": sources + ["golden_test.cpp"], "skipped": skipped, **g.counts}


_HARNESS = r'''// Generated by @GENERATOR@: checks the C++ device manager core against the Python reference.
#include <cmath>
#include <cstdio>
#include <cstring>

#include "gencube_dm.hpp"
@INCLUDES@

using namespace gencube_dm;

struct Event { bool write; const uint8_t* data; size_t len; };

static int g_fail = 0;
static int g_checks = 0;

static void fail(const char* unit, const char* what, const char* why) {
  g_fail++;
  std::printf("FAIL %s %s: %s\n", unit, what, why);
}

static bool close_enough(double a, double b) {
  const double scale = std::fabs(a) > std::fabs(b) ? std::fabs(a) : std::fabs(b);
  return std::fabs(a - b) <= 1e-6 * scale + 1e-9;
}

static void check_request(const char* unit, const char* name, const UnitDef& u, const MessageDef& m, bool is_command, const Value* args, uint32_t address, const uint8_t* want, size_t n) {
  uint8_t out[MAX_FRAME];
  g_checks++;
  const size_t got = encode_request(u, m, is_command, args, address, out, sizeof out);
  if (got != n || std::memcmp(out, want, n) != 0) fail(unit, name, "request frame differs from the reference");
}

static void check_reply(const char* unit, const char* name, const UnitDef& u, const MessageDef& m, uint32_t address, const uint8_t* frame, size_t n, const Value* want, const double* eng_want, size_t count) {
  Value raw[MAX_VALUES];
  double eng[MAX_VALUES];
  g_checks++;
  const Status st = decode_reply(u, m, false, frame, n, address, raw, eng, MAX_VALUES);
  if (st != ST_OK) { fail(unit, name, "reply was not accepted"); return; }
  size_t vi = 0;
  for (uint8_t i = 0; i < m.nreply; i++) {
    const FieldDef& d = m.reply[i];
    const size_t k = (d.type == T_BYTES || d.type == T_STRING) ? 1 : d.count;
    for (size_t e = 0; e < k; e++, vi++) {
      if (d.type == T_BYTES || d.type == T_STRING || d.type == T_TEXT) {
        size_t len = raw[vi].len;
        if (d.type == T_STRING) { len = 0; while (len < raw[vi].len && raw[vi].p[len] != 0) len++; }
        if (len != want[vi].len || std::memcmp(raw[vi].p, want[vi].p, len) != 0) fail(unit, d.name, "bytes differ");
      } else if (d.type == T_F32 || d.type == T_F64 || d.type == T_FLOAT) {
        if (!close_enough(raw[vi].f, want[vi].f)) fail(unit, d.name, "raw real value differs");
      } else if (raw[vi].i != want[vi].i) fail(unit, d.name, "raw integer value differs");
      if (d.type != T_BYTES && d.type != T_STRING && d.type != T_TEXT && !close_enough(eng[vi], eng_want[vi])) fail(unit, d.name, "engineering value differs");
    }
  }
  if (vi != count) fail(unit, name, "value count differs");
}

class ReplayBus : public BusIf {
 public:
  ReplayBus(const Event* ev, size_t n, bool stream) : m_ev(ev), m_n(n), m_pos(0), m_stream(stream), m_bad(false) {}
  bool write(uint32_t, const uint8_t* data, size_t n) override {
    if (m_stream) while (m_pos < m_n && !m_ev[m_pos].write && m_ev[m_pos].len == 0) m_pos++;
    if (m_pos >= m_n || !m_ev[m_pos].write || m_ev[m_pos].len != n || std::memcmp(m_ev[m_pos].data, data, n) != 0) { m_bad = true; return true; }
    m_pos++;
    return true;
  }
  size_t read(uint32_t, uint8_t* data, size_t n, size_t cap) override {
    size_t got = 0;
    while (m_pos < m_n && !m_ev[m_pos].write) {
      size_t k = m_ev[m_pos].len;
      if (!m_stream && n && k > n) k = n;
      if (got + k > cap) break;
      std::memcpy(data + got, m_ev[m_pos].data, k);
      got += k;
      m_pos++;
      if (!m_stream) break;
    }
    return got;
  }
  bool finished() const { return m_pos == m_n; }
  bool bad() const { return m_bad; }
 private:
  const Event* m_ev; size_t m_n, m_pos; bool m_stream, m_bad;
};

class Capture : public Listener {
 public:
  Capture() : done(false), status(ST_BUSY) {}
  void on_done(uint8_t, uint8_t, Status st, uint32_t) override { done = true; status = st; }
  bool done; Status status;
};

static void check_transcript(const char* unit, const UnitDef& u, uint32_t address, int kind, int index, const Value* args, int nargs, const Event* ev, size_t n, Status want, bool stream) {
  ReplayBus bus(ev, n, stream);
  Capture cap;
  Core core;
  g_checks++;
  core.configure(&u, &bus, &cap, address);
  bool queued = kind == 0 ? core.command(static_cast<uint8_t>(index), args, static_cast<uint8_t>(nargs), 1)
              : kind == 1 ? core.read(static_cast<uint8_t>(index), 1)
                          : core.pattern(static_cast<uint8_t>(index), args, static_cast<uint8_t>(nargs), 1);
  if (!queued) { fail(unit, "transcript", "request was not queued"); return; }
  for (uint32_t now = 1; now < 600000 && !cap.done; now++) core.tick(now);
  if (!cap.done) { fail(unit, "transcript", "the core never finished"); return; }
  if (bus.bad()) fail(unit, "transcript", "the core wrote something the reference did not");
  if (cap.status != want) { char why[64]; std::snprintf(why, sizeof why, "status %d, reference %d", cap.status, want); fail(unit, "transcript", why); }
  if (!bus.bad() && cap.status == want) {
    size_t left = 0;
    for (size_t i = 0; i < n; i++) (void)left;
    if (!bus.finished()) {
      // writes left over mean the core stopped early
      bool writes_left = false;
      uint8_t tmp[MAX_FRAME];
      while (bus.read(address, tmp, 0, sizeof tmp)) {}
      writes_left = !bus.finished();
      if (writes_left) fail(unit, "transcript", "the reference sent more than the core");
    }
  }
}

@DECLS@

int main() {
@BODY@
  std::printf("%d checks, %d failures\n", g_checks, g_fail);
  return g_fail ? 1 : 0;
}
'''


def build_and_run(result: dict, lib_dir: str | Path, compiler: str = "g++") -> tuple[int, str]:
    """Compile the golden test with the core library and run it. Returns (exit code, output)."""
    import subprocess

    out = Path(result["dir"])
    lib = Path(lib_dir)
    exe = out / "golden_test"
    cmd = [compiler, "-std=c++11", "-O1", "-Wall", "-Wextra", "-I", str(lib), "-I", str(out), str(lib / "gencube_dm.cpp")] + [str(out / s) for s in result["sources"]] + ["-o", str(exe)]
    comp = subprocess.run(cmd, capture_output=True, text=True)
    if comp.returncode != 0:
        return comp.returncode, comp.stdout + comp.stderr
    run = subprocess.run([str(exe)], capture_output=True, text=True)
    return run.returncode, run.stdout + run.stderr
