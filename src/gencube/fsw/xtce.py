"""XTCE 1.2 ground database of a mission's telemetry and commands.

Housekeeping structures carry raw values, most significant byte first, one byte-aligned slot per
field; the conversion of each field is written as an XTCE polynomial calibrator, so the ground
computes the same engineering value as the device manager. Packets follow the PUS-C mapping of
``data/protocols/pus_mapping.yaml``.
"""

from __future__ import annotations

from pathlib import Path
from xml.etree import ElementTree as ET

from . import GENERATOR
from .model import UnitModel, pascal
from .pus import PusRow

NS = "http://www.omg.org/spec/XTCE/20180204"


def _e(parent, tag, text=None, **attrs):
    el = ET.SubElement(parent, f"{{{NS}}}{tag}", {k.rstrip("_"): str(v) for k, v in attrs.items() if v is not None})
    if text is not None:
        el.text = str(text)
    return el


def _int_encoding(parent, bits: int, signed: bool):
    return _e(parent, "IntegerDataEncoding", sizeInBits=bits, encoding="twosComplement" if signed else "unsigned", byteOrder="mostSignificantByteFirst")


def _unit_set(parent, unit):
    us = _e(parent, "UnitSet")
    if unit:
        _e(us, "Unit", unit)


def _calibrator(enc, coefficients):
    cal = _e(_e(enc, "DefaultCalibrator"), "PolynomialCalibrator")
    for k, c in enumerate(coefficients):
        _e(cal, "Term", coefficient=repr(float(c)), exponent=k)


def _param_type(types, name, ch) -> None:
    signed = ch.raw_type.startswith("i")
    if ch.raw_type == "string":
        t = _e(types, "StringParameterType", name=name)
        _unit_set(t, ch.unit)
        enc = _e(t, "StringDataEncoding", encoding="US-ASCII")
        _e(_e(enc, "SizeInBits"), "Fixed").append(_fixed(ch.raw_bits))
        return
    if ch.raw_type in ("f32", "f64"):
        t = _e(types, "FloatParameterType", name=name, sizeInBits=ch.raw_bits)
        _unit_set(t, ch.unit)
        _e(t, "FloatDataEncoding", sizeInBits=ch.raw_bits, encoding="IEEE754_1985", byteOrder="mostSignificantByteFirst")
        return
    if ch.conv_kind in ("linear", "polynomial"):
        t = _e(types, "FloatParameterType", name=name, sizeInBits=64)
        _unit_set(t, ch.unit)
        _calibrator(_int_encoding(t, ch.raw_bits, signed), ch.coefficients)
        return
    t = _e(types, "IntegerParameterType", name=name, signed="true" if signed else "false", sizeInBits=max(ch.raw_bits, 8))
    _unit_set(t, ch.unit)
    _int_encoding(t, ch.raw_bits, signed)


def _fixed(bits: int):
    el = ET.Element(f"{{{NS}}}FixedValue")
    el.text = str(bits)
    return el


def _header_types(types) -> None:
    for name, bits in (("uint1", 1), ("uint2", 2), ("uint3", 3), ("uint4", 4), ("uint8", 8), ("uint11", 11), ("uint14", 14), ("uint16", 16)):
        t = _e(types, "IntegerParameterType", name=name, signed="false", sizeInBits=max(bits, 8) if bits >= 8 else bits)
        _unit_set(t, None)
        _int_encoding(t, bits, False)
    t = _e(types, "BinaryParameterType", name="pus_time")
    _unit_set(t, None)
    enc = _e(t, "BinaryDataEncoding")
    _e(_e(enc, "SizeInBits"), "FixedValue", 56)


_CCSDS = [("ccsds_version", "uint3"), ("ccsds_type", "uint1"), ("ccsds_secondary_header", "uint1"), ("ccsds_apid", "uint11"),
          ("ccsds_sequence_flags", "uint2"), ("ccsds_sequence_count", "uint14"), ("ccsds_length", "uint16")]
_PUS_TM = [("pus_version", "uint4"), ("pus_time_status", "uint4"), ("pus_service", "uint8"), ("pus_subservice", "uint8"),
           ("pus_message_counter", "uint16"), ("pus_destination", "uint16"), ("pus_time", "pus_time")]


def _arg_type(types, name, arg, seen) -> str:
    if name in seen:
        return name
    seen.add(name)
    raw = arg.raw_type
    if raw in ("string", "text", "bytes"):
        t = _e(types, "StringArgumentType", name=name)
        _unit_set(t, arg.unit)
        enc = _e(t, "StringDataEncoding", encoding="US-ASCII")
        _e(_e(enc, "SizeInBits"), "Fixed").append(_fixed(8 * ((arg.count or 32) * (2 if raw == "bytes" else 1))))
        return name
    if arg.eng_float:
        bits = 64 if raw == "f64" else 32
        t = _e(types, "FloatArgumentType", name=name, sizeInBits=bits)
        _unit_set(t, arg.unit)
        _e(t, "FloatDataEncoding", sizeInBits=bits, encoding="IEEE754_1985", byteOrder="mostSignificantByteFirst")
        return name
    bits = {"u8": 8, "i8": 8, "bool": 8, "u16": 16, "i16": 16, "u24": 32, "i24": 32, "u32": 32, "i32": 32, "u64": 64, "i64": 64, "hex": 32, "dec": 32}.get(raw, 32)
    signed = raw.startswith("i") or raw == "dec"
    t = _e(types, "IntegerArgumentType", name=name, signed="true" if signed else "false", sizeInBits=bits)
    _unit_set(t, arg.unit)
    _int_encoding(t, bits, signed)
    return name


def build_xtce(mission_id: str, units: list[tuple[str, int, UnitModel, list[PusRow]]], lang: str = "en", date: str | None = None, version: str = "0.1") -> ET.ElementTree:
    """``units`` is a list of (designator, unit number, model, PUS rows)."""
    ET.register_namespace("xtce", NS)
    root = ET.Element(f"{{{NS}}}SpaceSystem", {"name": pascal(mission_id) or "Mission"})
    _e(root, "LongDescription", f"Generated by {GENERATOR}. Raw housekeeping values with calibrators; PUS-C packets as mapped in pus_mapping.yaml. "
       "The PUS header layout (time field of 7 bytes, 16-bit identifiers) is an assumption to settle at the architecture review.")
    _e(root, "Header", validationStatus="Draft", version=version, date=date)
    tm = _e(root, "TelemetryMetaData")
    types = _e(tm, "ParameterTypeSet")
    _header_types(types)
    params = _e(tm, "ParameterSet")
    for name, type_ref in _CCSDS + _PUS_TM + [("hk_structure_id", "uint16")]:
        _e(params, "Parameter", name=name, parameterTypeRef=type_ref)
    containers = _e(tm, "ContainerSet")
    c = _e(containers, "SequenceContainer", name="CcsdsPacket", abstract="true")
    el = _e(c, "EntryList")
    for name, _ in _CCSDS:
        _e(el, "ParameterRefEntry", parameterRef=name)
    c = _e(containers, "SequenceContainer", name="PusTm", abstract="true")
    el = _e(c, "EntryList")
    for name, _ in _PUS_TM:
        _e(el, "ParameterRefEntry", parameterRef=name)
    base = _e(c, "BaseContainer", containerRef="CcsdsPacket")
    cl = _e(_e(base, "RestrictionCriteria"), "ComparisonList")
    _e(cl, "Comparison", parameterRef="ccsds_type", value=0)
    _e(cl, "Comparison", parameterRef="ccsds_secondary_header", value=1)
    c = _e(containers, "SequenceContainer", name="HousekeepingReport", abstract="true")
    _e(_e(c, "EntryList"), "ParameterRefEntry", parameterRef="hk_structure_id")
    base = _e(c, "BaseContainer", containerRef="PusTm")
    cl = _e(_e(base, "RestrictionCriteria"), "ComparisonList")
    _e(cl, "Comparison", parameterRef="pus_service", value=3)
    _e(cl, "Comparison", parameterRef="pus_subservice", value=25)

    cm = _e(root, "CommandMetaData")
    arg_types = _e(cm, "ArgumentTypeSet")
    seen: set[str] = set()
    for name, bits in (("arg_uint8", 8), ("arg_uint16", 16)):
        t = _e(arg_types, "IntegerArgumentType", name=name, signed="false", sizeInBits=bits)
        _unit_set(t, None)
        _int_encoding(t, bits, False)
        seen.add(name)
    t = _e(arg_types, "IntegerArgumentType", name="arg_apid", signed="false", sizeInBits=16)
    _unit_set(t, None)
    _int_encoding(t, 11, False)
    metas = _e(cm, "MetaCommandSet")
    m = _e(metas, "MetaCommand", name="PusTc", abstract="true")
    al = _e(m, "ArgumentList")
    for name in ("apid", "service", "subservice", "source"):
        _e(al, "Argument", name=name, argumentTypeRef={"apid": "arg_apid", "source": "arg_uint16"}.get(name, "arg_uint8"))
    cc = _e(m, "CommandContainer", name="PusTcContainer")
    el = _e(cc, "EntryList")
    _e(el, "FixedValueEntry", binaryValue="18", sizeInBits=5)   # version 0, type 1, secondary header 1
    _e(el, "ArgumentRefEntry", argumentRef="apid")              # 11 bits
    _e(el, "FixedValueEntry", binaryValue="C000", sizeInBits=16)  # stand-alone packet, sequence count 0
    _e(el, "FixedValueEntry", binaryValue="0000", sizeInBits=16)  # length, filled by the ground system
    _e(el, "FixedValueEntry", binaryValue="29", sizeInBits=8)     # PUS version 2, acknowledge acceptance and completion
    _e(el, "ArgumentRefEntry", argumentRef="service")
    _e(el, "ArgumentRefEntry", argumentRef="subservice")
    _e(el, "ArgumentRefEntry", argumentRef="source")
    for mname, sub in (("HkEnable", 5), ("HkDisable", 6), ("HkOneShot", 27)):
        m = _e(metas, "MetaCommand", name=mname)
        b = _e(m, "BaseMetaCommand", metaCommandRef="PusTc")
        aal = _e(b, "ArgumentAssignmentList")
        _e(aal, "ArgumentAssignment", argumentName="service", argumentValue=3)
        _e(aal, "ArgumentAssignment", argumentName="subservice", argumentValue=sub)
        _e(_e(m, "ArgumentList"), "Argument", name="structure_id", argumentTypeRef="arg_uint16")
        cc = _e(m, "CommandContainer", name=mname + "Container")
        el = _e(cc, "EntryList")
        _e(el, "FixedValueEntry", binaryValue="01", sizeInBits=8)  # one structure
        _e(el, "ArgumentRefEntry", argumentRef="structure_id")
        _e(cc, "BaseContainer", containerRef="PusTcContainer")

    for designator, number, model, rows in units:
        sysname = pascal(designator)
        sub = _e(root, "SpaceSystem", name=sysname)
        _e(sub, "LongDescription", f"Unit {designator}, record {model.protocol.id}, class {model.unit_class}.")
        utm = _e(sub, "TelemetryMetaData")
        utypes = _e(utm, "ParameterTypeSet")
        uparams = _e(utm, "ParameterSet")
        ucont = _e(utm, "ContainerSet")
        for it in model.items:
            if not it.channels:
                continue
            for ch in it.channels:
                _param_type(utypes, ch.name + "_t", ch)
                p = _e(uparams, "Parameter", name=ch.name, parameterTypeRef=ch.name + "_t")
                text = ch.description.get(lang) or ch.description.get("en") or ""
                if ch.class_field:
                    text = (text + " " if text else "") + f"[class field {ch.class_field}]"
                if ch.conv_kind == "vendor_curve":
                    text += " [raw value: vendor curve, no calibrator]"
                if text:
                    _e(p, "LongDescription", text)
            c = _e(ucont, "SequenceContainer", name=pascal(it.name) + "Report")
            el = _e(c, "EntryList")
            for ch in it.channels:
                _e(el, "ParameterRefEntry", parameterRef=ch.name)
            base = _e(c, "BaseContainer", containerRef="/" + root.get("name") + "/HousekeepingReport")
            cl = _e(_e(base, "RestrictionCriteria"), "ComparisonList")
            _e(cl, "Comparison", parameterRef="/" + root.get("name") + "/hk_structure_id", value=number * 256 + it.number)
        ucm = _e(sub, "CommandMetaData")
        uargs = _e(ucm, "ArgumentTypeSet")
        umetas = _e(ucm, "MetaCommandSet")
        useen: set[str] = set()
        for cmd in model.commands + model.pattern_commands:
            m = _e(umetas, "MetaCommand", name=pascal(cmd.name))
            text = cmd.description.get(lang) or cmd.description.get("en")
            if text:
                _e(m, "LongDescription", text)
            b = _e(m, "BaseMetaCommand", metaCommandRef="/" + root.get("name") + "/PusTc")
            aal = _e(b, "ArgumentAssignmentList")
            _e(aal, "ArgumentAssignment", argumentName="service", argumentValue=8)
            _e(aal, "ArgumentAssignment", argumentName="subservice", argumentValue=1)
            if cmd.args:
                al = _e(m, "ArgumentList")
                for a in cmd.args:
                    tname = _arg_type(uargs, f"{pascal(cmd.name)}_{a.name}_t", a, useen)
                    _e(al, "Argument", name=a.name, argumentTypeRef=tname)
            cc = _e(m, "CommandContainer", name=pascal(cmd.name) + "Container")
            el = _e(cc, "EntryList")
            _e(el, "FixedValueEntry", binaryValue=f"{number * 256 + cmd.number:04X}", sizeInBits=16)  # function identifier
            for a in cmd.args:
                _e(el, "ArgumentRefEntry", argumentRef=a.name)
            _e(cc, "BaseContainer", containerRef="/" + root.get("name") + "/PusTcContainer")
        if not len(uargs):
            ucm.remove(uargs)
    ET.indent(root, space="  ")
    return ET.ElementTree(root)


def write_xtce(tree: ET.ElementTree, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tree.write(path, encoding="UTF-8", xml_declaration=True)
    return path


def find_schema() -> Path | None:
    """The XTCE 1.2 schema file, when one was placed on this machine (it is not shipped in the repository)."""
    import os

    for candidate in (os.environ.get("GENCUBE_XTCE_XSD"), Path.home() / ".gencube" / "cache" / "xtce" / "SpaceSystemV1.2.xsd"):
        if candidate and Path(candidate).is_file():
            return Path(candidate)
    return None


def validate_xtce(path: str | Path, schema: str | Path | None = None) -> list[str]:
    """Validate against the XTCE schema with lxml. Returns the error lines (empty when valid).

    Raises RuntimeError when lxml or the schema file is not available.
    """
    schema = Path(schema) if schema else find_schema()
    if schema is None:
        raise RuntimeError("no XTCE schema file; set GENCUBE_XTCE_XSD")
    try:
        from lxml import etree
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("lxml is not installed") from exc
    doc = etree.parse(str(schema))
    for imp in doc.getroot().iter("{http://www.w3.org/2001/XMLSchema}import"):
        local_xml = schema.parent / "xml.xsd"
        if local_xml.is_file():
            imp.set("schemaLocation", local_xml.as_uri())
    xs = etree.XMLSchema(doc)
    target = etree.parse(str(path))
    if xs.validate(target):
        return []
    return [f"line {e.line}: {e.message}" for e in xs.error_log]
