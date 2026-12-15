"""Validator of UnitProtocol records against the closed lists and against the class interface they claim."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from . import codec
from .engine import io_spec
from .i18n import t
from .spec import ResolvedClass, Spec, load_spec, normalise_field

_NUMERIC = {"u8", "i8", "u16", "i16", "u24", "i24", "u32", "i32", "u64", "i64", "f32", "f64", "bool", "bitfield", "hex", "dec", "float"}
_BLOB = {"bytes", "string", "text"}


@dataclass
class Finding:
    severity: str  # error, warning or info
    code: str      # key under validate.* in the message catalogue
    where: str
    params: dict[str, Any] = field(default_factory=dict)

    def text(self, lang: str = "en") -> str:
        return t(f"validate.{self.code}", lang, where=self.where, **self.params)

    def line(self, lang: str = "en") -> str:
        return f"[{t('severity.' + self.severity, lang)}] {self.where}: {self.text(lang)}"


@dataclass
class Report:
    record: str
    unit_class: str
    shape: str | None
    findings: list[Finding] = field(default_factory=list)
    mapped_ops: list[str] = field(default_factory=list)
    mapped_fields: list[str] = field(default_factory=list)
    missing_ops: list[str] = field(default_factory=list)
    missing_fields: list[str] = field(default_factory=list)
    hooks: list[str] = field(default_factory=list)
    extras: list[str] = field(default_factory=list)

    @property
    def errors(self) -> list[Finding]:
        return [f for f in self.findings if f.severity == "error"]

    @property
    def ok(self) -> bool:
        return not self.errors

    def format(self, lang: str = "en") -> str:
        lines = [t("validate.header", lang, record=self.record, unit_class=self.unit_class + (f"/{self.shape}" if self.shape else ""))]
        lines += ["  " + f.line(lang) for f in self.findings]
        lines.append("  " + t("validate.coverage", lang, ops=len(self.mapped_ops), ops_missing=len(self.missing_ops),
                              fields=len(self.mapped_fields), fields_missing=len(self.missing_fields), extras=len(self.extras), hooks=len(self.hooks)))
        lines.append("  " + t("validate.result_ok" if self.ok else "validate.result_bad", lang, errors=len(self.errors)))
        return "\n".join(lines)


def radio_shape(protocol) -> str | None:
    """Shape of a UHF radio record. The core schema has no field for it, so it is read from the family."""
    if str(protocol.unit_class) != "uhf_radio":
        return None
    return "network_node" if str(protocol.family) == "csp" else "frame_modem"


def hand_written_hooks(protocol, spec: Spec | None = None) -> list[str]:
    """Names of the hooks a record leaves to hand-written code."""
    spec = spec or load_spec()
    hooks = []
    if str(protocol.framing.style) == "custom" and protocol.framing.hook and protocol.framing.hook not in spec.builtin_hooks:
        hooks.append(f"framing:{protocol.framing.hook}")
    for pat in protocol.patterns:
        if str(pat.use) == "custom" and pat.hook:
            hooks.append(f"pattern:{pat.hook}")
    for kind, items in (("command", protocol.commands), ("telemetry", protocol.telemetry)):
        for name, item in items.items():
            fields = (item.args + item.reply) if kind == "command" else item.fields
            for f in fields:
                if f.convert is not None and f.convert.kind == "vendor_curve":
                    hooks.append(f"curve:{f.convert.curve or name + '.' + f.name}")
    return sorted(set(hooks))


def validate_protocol(protocol, spec: Spec | None = None, strict: bool = False) -> Report:
    """Check a record. ``strict`` turns gaps in the class interface into errors."""
    spec = spec or load_spec()
    family = str(protocol.family)
    shape = radio_shape(protocol)
    rep = Report(protocol.id, str(protocol.unit_class), shape)
    add = lambda sev, code, where, **p: rep.findings.append(Finding(sev, code, where, p))
    text_family = family == "ascii"
    io_family = family == "analogue_discrete"

    # -- provenance ---------------------------------------------------------------
    prov = protocol.provenance
    if prov.confidence is None or str(prov.confidence) == "unknown":
        add("warning", "no_confidence", "provenance")
    if prov.source is None or not prov.source.title:
        add("warning", "no_source", "provenance")

    # -- family, transport, framing ---------------------------------------------------
    fam = spec.families.get(family)
    if family == "unknown":
        add("error", "family_unknown", "family")
        fam = {"buses": [], "framings": [], "executable": False}
    elif fam.get("executable") == "partial":
        add("info", "family_partial", "family", family=family)
    if not protocol.transports:
        add("error", "no_transport", "transports")
    for name, tr in protocol.transports.items():
        if fam["buses"] and str(tr.bus) not in fam["buses"]:
            add("error", "bus_family", f"transports.{name}", bus=str(tr.bus), family=family, allowed=", ".join(fam["buses"]))
        if tr.address is None and str(tr.bus) in ("i2c", "can") or (family in ("csp", "canopen") and tr.address is None):
            add("info", "no_address", f"transports.{name}")
    style = str(protocol.framing.style)
    fr = spec.framings.get(style)
    if fr is None:
        add("error", "framing_unknown", "framing.style", style=style)
        fr = {"params": {}, "checksums": []}
    elif fam["framings"] and style not in fam["framings"]:
        add("error", "framing_family", "framing.style", style=style, family=family, allowed=", ".join(fam["framings"]))
    if style == "custom":
        if not protocol.framing.hook:
            add("error", "custom_no_hook", "framing")
        elif protocol.framing.hook not in spec.builtin_hooks:
            add("info", "hook_needed", "framing", hook=protocol.framing.hook)
    elif protocol.framing.hook:
        add("warning", "hook_ignored", "framing", hook=protocol.framing.hook)
    checksum = protocol.framing.checksum or fr.get("default_checksum") or "none"
    if checksum not in spec.checksums:
        add("error", "checksum_unknown", "framing.checksum", checksum=checksum, allowed=", ".join(spec.checksums))
    elif fr.get("checksums") and checksum not in fr["checksums"]:
        add("error", "checksum_framing", "framing.checksum", checksum=checksum, style=style, allowed=", ".join(fr["checksums"]))
    for pname, value in protocol.framing.params.items():
        pdef = (fr.get("params") or {}).get(pname)
        if pdef is None:
            add("error", "param_unknown", f"framing.params.{pname}", style=style, allowed=", ".join(fr.get("params") or {}) or "-")
        elif not _param_ok(pdef, value):
            add("error", "param_type", f"framing.params.{pname}", expected=pdef["type"])

    # -- commands and telemetry ---------------------------------------------------------
    multi_byte = False

    def check_fields(where: str, fields, text: bool, total: int | None) -> None:
        nonlocal multi_byte
        names = [f.name for f in fields]
        for dup in sorted({n for n in names if names.count(n) > 1}):
            add("error", "field_duplicate", where, field=dup)
        specs = []
        for f in fields:
            fw = f"{where}.{f.name}"
            try:
                ts = codec.parse_type(f.type or ("bitfield" if f.bits else None))
            except codec.CodecError as exc:
                add("error", "type_unknown", fw, detail=str(exc))
                return
            specs.append(ts)
            if ts.is_text != text and not (text and f.bits):
                add("error", "type_wrong_family", fw, type=f.type or "bitfield", family=family)
                return
            if ts.size and ts.size > 1 and ts.base not in ("bytes", "string") and (ts.size // (ts.count or 1)) > 1:
                multi_byte = True
            if f.bits and (len(f.bits) != 2 or f.bits[0] > f.bits[1] or f.bits[0] < 0):
                add("error", "bits_bad", fw)
                return
            conv = f.convert
            if conv is not None:
                n = len(conv.coefficients)
                if conv.kind == "linear" and n != 2:
                    add("error", "conv_linear", fw, count=n)
                if conv.kind == "polynomial" and n < 2:
                    add("error", "conv_polynomial", fw, count=n)
                if conv.kind == "lookup" and not conv.table:
                    add("error", "conv_lookup", fw)
                if conv.kind == "vendor_curve":
                    add("info", "curve_hook", fw, curve=conv.curve or "?")
                if conv.kind in ("linear", "polynomial") and ts.base in _BLOB:
                    add("error", "conv_on_blob", fw)
                if conv.kind != "none" and not f.unit:
                    add("info", "conv_no_unit", fw)
        if text:
            return
        try:
            slots = codec.layout(fields)
        except codec.CodecError as exc:
            add("error", "layout", where, detail=str(exc))
            return
        spans = []
        for s in slots:
            if s.size is None:
                if s is not slots[-1]:
                    add("error", "open_field_not_last", f"{where}.{s.name}")
                continue
            if total is not None and s.offset + s.size > total:
                add("error", "field_past_end", f"{where}.{s.name}", end=s.offset + s.size, total=total)
            if not s.bits:
                spans.append((s.offset, s.offset + s.size, s.name))
        spans.sort()
        for (a0, a1, an), (b0, b1, bn) in zip(spans, spans[1:]):
            if b0 < a1:
                add("error", "field_overlap", where, first=an, second=bn)

    codes_seen: dict[Any, str] = {}
    for name, cmd in protocol.commands.items():
        where = f"commands.{name}"
        if cmd.code is None:
            add("error", "no_code", where)
        elif text_family or io_family:
            if not isinstance(cmd.code, str):
                add("error", "code_not_text", where, family=family)
            elif io_family:
                _check_io(add, where, cmd.code, ("pwm", "gpio", "pulse", "dac"))
            else:
                for place in codec._PLACE.findall(cmd.code):
                    if place not in {a.name for a in cmd.args}:
                        add("error", "template_arg", where, name=place)
                for a in cmd.args:
                    if "{" + a.name + "}" not in cmd.code:
                        add("error", "arg_not_in_template", f"{where}.{a.name}")
        elif not isinstance(cmd.code, list) or not cmd.code or any(not 0 <= int(b) <= 255 for b in cmd.code):
            add("error", "code_not_bytes", where, family=family)
        else:
            key = (tuple(cmd.code), codec.block_size(cmd.args) if _types_ok(cmd.args) else None)
            if key in codes_seen:
                add("warning", "code_shared", where, other=codes_seen[key])
            codes_seen[key] = name
            if family == "canopen" and len(cmd.code) < 3:
                add("error", "sdo_code", where)
        check_fields(where + ".args", cmd.args, text_family, None)
        check_fields(where + ".reply", cmd.reply, text_family, cmd.reply_len if not text_family else None)
        if cmd.pattern is not None and str(cmd.pattern) not in spec.patterns:
            add("error", "pattern_unknown", where, use=str(cmd.pattern))

    stream_items: set[str] = set()
    for pat in protocol.patterns:
        if str(pat.use) == "stream_parse":
            stream_items.update(x.strip() for x in pat.roles.get("messages", "").split(",") if x.strip())
    for name, tm in protocol.telemetry.items():
        where = f"telemetry.{name}"
        if tm.request is None:
            if name not in stream_items:
                add("error", "no_request", where)
        elif text_family or io_family:
            if not isinstance(tm.request, str):
                add("error", "code_not_text", where, family=family)
            elif io_family:
                _check_io(add, where, tm.request, ("adc", "gpio"))
                if _types_ok(tm.fields) and len(io_spec(tm.request)[1]) * 2 < (codec.block_size(tm.fields) or 0):
                    add("error", "io_channels", where)
        elif not isinstance(tm.request, list) or not tm.request:
            add("error", "code_not_bytes", where, family=family)
        elif family == "canopen" and len(tm.request) != 3:
            add("error", "sdo_code", where)
        if not tm.fields:
            add("warning", "no_fields", where)
        check_fields(where, tm.fields, text_family and str(protocol.framing.params.get("reply_format", "text")) == "text", tm.reply_len if not text_family else None)
        if not text_family and not io_family and tm.reply_len is None and tm.fields and _types_ok(tm.fields) and codec.block_size(tm.fields) is None:
            add("warning", "no_reply_len", where)
        if family == "canopen" and _types_ok(tm.fields) and (codec.block_size(tm.fields) or 0) > 4:
            add("error", "sdo_size", where)
        if tm.period_s is not None and tm.period_s <= 0:
            add("error", "period_bad", where)
    if multi_byte and protocol.framing.endian is None and not text_family:
        add("error", "no_endian", "framing.endian")

    # -- timing and patterns ---------------------------------------------------------------
    tim = protocol.timing
    if tim.watchdog_command and tim.watchdog_command not in protocol.commands:
        add("error", "role_target", "timing.watchdog_command", role="watchdog_command", target=tim.watchdog_command, kind="command")
    for k, pat in enumerate(protocol.patterns):
        where = f"patterns[{k}]"
        use = str(pat.use)
        pdef = spec.patterns.get(use)
        if pdef is None:
            add("error", "pattern_unknown", where, use=use)
            continue
        if use == "custom":
            if not pat.hook:
                add("error", "custom_no_hook", where)
            else:
                add("info", "hook_needed", where, hook=pat.hook)
            continue
        for role, rdef in pdef["roles"].items():
            target = pat.roles.get(role)
            if target is None:
                if rdef.get("required"):
                    add("error", "role_missing", where, role=role, use=use)
                continue
            kind = rdef["kind"]
            if kind == "command" and target not in protocol.commands:
                add("error", "role_target", where, role=role, target=target, kind=kind)
            elif kind == "telemetry" and target not in protocol.telemetry:
                add("error", "role_target", where, role=role, target=target, kind=kind)
            elif kind == "telemetry_list":
                for item in (x.strip() for x in target.split(",")):
                    if item not in protocol.telemetry:
                        add("error", "role_target", where, role=role, target=item, kind="telemetry")
            elif kind == "field":
                owner = pat.roles.get(rdef["of"])
                fields = protocol.telemetry[owner].fields if owner in protocol.telemetry else []
                if target not in {f.name for f in fields}:
                    add("error", "role_target", where, role=role, target=target, kind=f"field of {owner}")
        for role, value in pat.roles.items():
            if role in pdef["roles"]:
                continue
            if role not in pdef["params"]:
                add("error", "role_unknown", where, role=role, use=use)
            else:
                try:
                    float(value)
                except ValueError:
                    add("error", "param_type", f"{where}.{role}", expected=pdef["params"][role]["type"])
        if use == "periodic_kick" and "period_s" not in pat.roles and not tim.watchdog_period_s:
            add("error", "kick_no_period", where)
        if use == "read_modify_write" and pat.roles.get("write") in protocol.commands and not protocol.commands[pat.roles["write"]].args:
            add("error", "rmw_no_arg", where)

    # -- class interface -----------------------------------------------------------------
    cls = spec.class_for(str(protocol.unit_class))
    resolved = spec.resolve(str(protocol.unit_class), shape)
    if cls is None:
        add("info", "no_class", "unit_class", unit_class=str(protocol.unit_class))
    elif cls.status == "proposal":
        add("info", "class_proposal", "unit_class", unit_class=cls.id)
    hooks = {p.hook for p in protocol.patterns if str(p.use) == "custom" and p.hook}
    mapped_ops: dict[str, str] = {}
    for name, cmd in protocol.commands.items():
        if not cmd.class_op:
            continue
        where = f"commands.{name}"
        op = resolved.operations.get(cmd.class_op)
        if op is None:
            add("error", "class_op_unknown", where, op=cmd.class_op, cls=resolved.id)
            continue
        mapped_ops[cmd.class_op] = name
        want = {a.name: a for a in op.args}
        have = {a.name: a for a in cmd.args}
        if set(want) != set(have):
            add("error", "class_op_args", where, op=cmd.class_op, expected=", ".join(want) or "-", found=", ".join(have) or "-")
            continue
        for aname, ca in want.items():
            _check_item(add, f"{where}.{aname}", have[aname], ca.type, ca.unit, f"{cmd.class_op}({aname})")
    for op_name, target in protocol.class_interface.items():
        where = f"class_interface.{op_name}"
        if op_name not in resolved.operations:
            add("error", "class_op_unknown", where, op=op_name, cls=resolved.id)
        elif target in protocol.commands or target in protocol.telemetry or target in hooks:
            mapped_ops.setdefault(op_name, target)
        else:
            add("error", "class_map_target", where, target=target)
    mapped_fields: dict[str, str] = {}
    for kind, items in (("telemetry", protocol.telemetry), ("commands", protocol.commands)):
        for name, item in items.items():
            for f in (item.fields if kind == "telemetry" else item.reply):
                where = f"{kind}.{name}.{f.name}"
                if not f.class_field:
                    if kind == "telemetry":
                        rep.extras.append(f"{name}.{f.name}")
                    continue
                key = normalise_field(f.class_field)
                is_array = False
                try:
                    is_array = codec.parse_type(f.type or ("bitfield" if f.bits else None)).is_array
                except codec.CodecError:
                    pass
                ct = resolved.telemetry.get(key) or (resolved.telemetry.get(key + "[]") if is_array else None)
                if ct is None:
                    add("error", "class_field_unknown", where, field=f.class_field, cls=resolved.id)
                    continue
                if f.class_field in mapped_fields:
                    add("error", "class_field_twice", where, field=f.class_field, other=mapped_fields[f.class_field])
                mapped_fields[f.class_field] = where
                _check_item(add, where, f, ct.type, ct.unit, f.class_field)
    covered = {normalise_field(k) for k in mapped_fields} | {normalise_field(k) + "[]" for k in mapped_fields}
    groups_ops, groups_tm = _groups(resolved.operations), _groups(resolved.telemetry)
    for op_name, op in resolved.operations.items():
        if not op.required or op.provided_by or op_name in mapped_ops:
            continue
        if op.one_of and any(o in mapped_ops for o in groups_ops[op.one_of]):
            continue
        rep.missing_ops.append(op_name)
    for tm_name, ct in resolved.telemetry.items():
        if not ct.required or tm_name in covered:
            continue
        if ct.one_of and any(o in covered for o in groups_tm[ct.one_of]):
            continue
        rep.missing_fields.append(tm_name)
    gap = "error" if strict else ("info" if io_family else "warning")
    for name in rep.missing_ops:
        add(gap, "class_op_missing", "class_interface", op=name, origin=resolved.origin[name])
    for name in rep.missing_fields:
        add(gap, "class_field_missing", "class_interface", field=name, origin=resolved.origin[name])
    rep.mapped_ops = sorted(mapped_ops)
    rep.mapped_fields = sorted(mapped_fields)
    rep.hooks = hand_written_hooks(protocol, spec)
    return rep


def _groups(items: dict) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for name, item in items.items():
        if item.one_of:
            out.setdefault(item.one_of, []).append(name)
    return out


def _types_ok(fields) -> bool:
    try:
        codec.layout(fields)
        return True
    except codec.CodecError:
        return False


def _param_ok(pdef: dict, value: Any) -> bool:
    kind = pdef["type"]
    if kind == "int":
        return isinstance(value, int) and not isinstance(value, bool)
    if kind == "bool":
        return isinstance(value, bool)
    if kind == "text":
        return isinstance(value, str)
    if kind == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if kind == "enum":
        return value in pdef["values"]
    if kind == "bytes":
        return isinstance(value, list) and value and all(isinstance(b, int) and 0 <= b <= 255 for b in value)
    if kind == "header":
        ok_roles = {"id", "length", "header_length", "const"}
        return (isinstance(value, list) and value and all(isinstance(h, dict) and h.get("type") in ("u8", "u16", "u24", "u32") and h.get("role", "const") in ok_roles for h in value)
                and sum(1 for h in value if h.get("role") == "id") == 1 and sum(1 for h in value if h.get("role") == "length") == 1)
    return True


def _check_io(add, where: str, text: str, kinds: tuple[str, ...]) -> None:
    try:
        kind, channels = io_spec(text)
    except ValueError:
        add("error", "io_spec", where, allowed=", ".join(kinds))
        return
    if kind not in kinds or not channels:
        add("error", "io_spec", where, allowed=", ".join(kinds))


def _check_item(add, where: str, f, class_type: str, class_unit: str | None, target: str) -> None:
    """Type and unit of a record field against the class item it is mapped to."""
    try:
        have = codec.parse_type(f.type or ("bitfield" if f.bits else None))
        want = codec.parse_type(class_type)
    except codec.CodecError:
        return
    if (want.base in _BLOB) != (have.base in _BLOB):
        add("error", "class_type", where, target=target, expected=class_type, found=f.type or "bitfield")
    elif want.is_array and have.is_array and want.count != have.count:
        add("error", "class_type", where, target=target, expected=class_type, found=f.type or "bitfield")
    elif want.base == "bool" and f.convert is not None and f.convert.kind in ("linear", "polynomial"):
        add("error", "class_type", where, target=target, expected=class_type, found="converted value")
    elif want.base not in ("f32", "f64") and want.base not in _BLOB and f.convert is not None and f.convert.kind in ("linear", "polynomial"):
        add("warning", "class_integer_converted", where, target=target, expected=class_type)
    if class_unit:
        if not f.unit:
            add("warning", "class_unit_missing", where, target=target, expected=class_unit)
        elif f.unit != class_unit:
            add("error", "class_unit", where, target=target, expected=class_unit, found=f.unit)
