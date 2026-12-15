"""Property tests on framings, checksums and field packing."""

import random

import pytest

from gencube.fsw import checksums, codec, load_spec
from gencube.fsw.framing import FrameError, make_framer

hypothesis = pytest.importorskip("hypothesis")
from hypothesis import given, settings, strategies as st  # noqa: E402

SPEC = load_spec()
BINARY = [
    ({"style": "none", "checksum": "crc8"}, "command_response", 0x2A),
    ({"style": "none", "checksum": "crc16_ccitt_false", "endian": "big"}, "command_response", 0x2A),
    ({"style": "slip_crc16_ccitt", "params": {"src": 0x11}}, "binary_framed", 0x33),
    ({"style": "slip_crc16_ccitt", "params": {"addressed": False}}, "binary_framed", None),
    ({"style": "esc_1f_som_eom", "checksum": "crc16_xmodem"}, "binary_framed", None),
    ({"style": "esc_1f_som_eom"}, "binary_framed", None),
    ({"style": "sync_len_crc32"}, "binary_framed", None),
    ({"style": "sync_len_crc32", "endian": "big", "params": {"sync": [0x5A, 0xA5], "header": [{"role": "header_length", "type": "u8"}, {"role": "id", "type": "u16"}, {"role": "const", "type": "u8", "value": 7}, {"role": "length", "type": "u16"}]}}, "binary_framed", None),
    ({"style": "ubx"}, "binary_framed", None),
    ({"style": "csp", "checksum": "crc32c"}, "csp", 9),
    ({"style": "csp", "checksum": "none"}, "csp", 9),
]
TEXT = [
    ({"style": "ascii_line_crc32"}, "ascii"),
    ({"style": "ascii_bracket_crc16_xmodem"}, "ascii"),
    ({"style": "custom", "hook": "nmea0183"}, "ascii"),
]
payloads = st.binary(min_size=0, max_size=60)
text = st.text(alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789+,.-", min_size=1, max_size=40)


def framer(case):
    return make_framer(SPEC, case[0], case[2] if len(case) > 2 else None, case[1])


@pytest.mark.parametrize("case", BINARY, ids=lambda c: c[0]["style"] + "/" + str(c[0].get("checksum", "")))
@settings(max_examples=40, deadline=None)
@given(payload=payloads, ident=st.binary(min_size=2, max_size=2))
def test_binary_frames_round_trip_both_ways(case, payload, ident):
    fr = framer(case)
    n = fr.id_len if fr.id_len is not None else 2
    if fr.style == "slip_crc16_ccitt":
        ident = bytes([ident[0] & 0x1F])
    if fr.style == "csp":
        ident = bytes([ident[0] & 0x3F])
    ident = ident[:n]
    req = fr.decode_request(fr.encode_request(ident, payload))
    assert bytes(req.ident) + bytes(req.payload) == ident + payload
    rep = fr.decode_reply(fr.encode_reply(ident, payload))
    assert bytes(rep.payload) == payload
    if fr.id_len is not None:
        assert bytes(rep.ident) == ident


@pytest.mark.parametrize("case", [c for c in BINARY if c[0].get("checksum", "x") != "none" and not (c[0]["style"] == "esc_1f_som_eom" and "checksum" not in c[0])],
                         ids=lambda c: c[0]["style"] + "/" + str(c[0].get("checksum", "")))
@settings(max_examples=40, deadline=None)
@given(payload=st.binary(min_size=1, max_size=40), where=st.integers(min_value=0, max_value=10_000), bit=st.integers(min_value=0, max_value=7))
def test_one_flipped_bit_never_passes_as_the_same_message(case, payload, where, bit):
    fr = framer(case)
    ident = bytes([0x05, 0x01])[: fr.id_len if fr.id_len is not None else 2]
    frame = bytearray(fr.encode_reply(ident, payload))
    pos = where % len(frame)
    if fr.style == "csp" and pos < 4:
        return   # the CSP version 1 header is outside its CRC; a flipped flag there is not detected by the protocol
    frame[pos] ^= 1 << bit
    try:
        got = fr.decode_reply(bytes(frame))
    except FrameError:
        return
    # accepted: this can only be a change the framing does not protect (unescaped duplicate delimiters, reserved CSP bits)
    assert bytes(got.payload) == payload


@pytest.mark.parametrize("case", [c for c in BINARY if c[0]["style"] not in ("none", "csp")], ids=lambda c: c[0]["style"] + "/" + str(c[0].get("checksum", "")))
@settings(max_examples=30, deadline=None)
@given(messages=st.lists(st.binary(min_size=0, max_size=30), min_size=1, max_size=4), seed=st.integers(0, 2**16), chunk=st.integers(1, 17))
def test_stream_is_cut_into_the_frames_that_were_sent(case, messages, seed, chunk):
    fr = framer(case)
    ident = bytes([0x05, 0x01])[: fr.id_len]
    stream = b"".join(fr.encode_reply(ident, m) for m in messages)
    buf, out = bytearray(), []
    for k in range(0, len(stream), chunk):   # bytes arrive in pieces
        buf += stream[k: k + chunk]
        frames, _ = fr.split(buf)
        out += [bytes(fr.decode_reply(f).payload) for f in frames]
    assert out == messages


@pytest.mark.parametrize("case", [c for c in BINARY if c[0]["style"] in ("sync_len_crc32", "ubx")] + [BINARY[2]], ids=lambda c: c[0]["style"])
@settings(max_examples=30, deadline=None)
@given(noise=st.binary(min_size=1, max_size=40), payload=st.binary(min_size=1, max_size=30))
def test_stream_resynchronises_after_noise(case, noise, payload):
    fr = framer(case)
    ident = bytes([0x05, 0x01])[: fr.id_len]
    if fr.style == "slip_crc16_ccitt":
        noise = noise.replace(b"\xC0", b"\x00")
    buf = bytearray(noise + fr.encode_reply(ident, payload) + fr.encode_reply(ident, payload))
    frames, _ = fr.split(buf)
    good = []
    for f in frames:
        try:
            good.append(bytes(fr.decode_reply(f).payload))
        except FrameError:
            pass
    assert good[-1:] == [payload]


@pytest.mark.parametrize("case", TEXT, ids=lambda c: c[0].get("hook") or c[0]["style"])
@settings(max_examples=40, deadline=None)
@given(body=text, garbage=st.text(alphabet="xyz#@", max_size=10))
def test_text_frames_round_trip_and_reject_damage(case, body, garbage):
    fr = framer(case)
    frame = fr.encode_reply("", body) if not case[0].get("hook") else fr.encode_reply("GPGGA", body)
    if fr.style == "ascii_line_crc32":
        garbage = ""   # a line has no start mark: noise before it is caught by the checksum, checked below
    buf = bytearray(garbage.encode() + frame)
    frames, _ = fr.split(buf)
    assert len(frames) == 1
    msg = fr.decode_reply(frames[0])
    assert msg.payload == body
    damaged = bytearray(frames[0])
    k = 1 + (len(body) // 2) if not case[0].get("hook") else 8 + len(body) // 2
    damaged[min(k, len(damaged) - 4)] ^= 0x01
    with pytest.raises(FrameError):
        fr.decode_reply(bytes(damaged))


def test_known_frames():
    ubx = make_framer(SPEC, {"style": "ubx"}, None, "binary_framed")
    assert ubx.encode_request(bytes([0x01, 0x07]), b"") == bytes([0xB5, 0x62, 0x01, 0x07, 0x00, 0x00, 0x08, 0x19])
    nmea = make_framer(SPEC, {"style": "custom", "hook": "nmea0183"}, None, "ascii")
    line = b"$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*47\r\n"   # the widely quoted example sentence
    msg = nmea.decode_reply(line)
    assert msg.ident == "GPGGA" and msg.payload.startswith("123519,4807.038,N")
    slip = make_framer(SPEC, {"style": "slip_crc16_ccitt", "params": {"addressed": False}}, None, "binary_framed")
    frame = slip.encode_request(bytes([0x01]), bytes([0xC0, 0xDB]))
    assert frame[0] == 0xC0 and frame[-1] == 0xC0 and bytes([0xDB, 0xDC, 0xDB, 0xDD]) in frame
    esc = make_framer(SPEC, {"style": "esc_1f_som_eom"}, None, "binary_framed")
    assert esc.encode_request(bytes([0x80]), bytes([0x1F])) == bytes([0x1F, 0x7F, 0x80, 0x1F, 0x1F, 0x1F, 0xFF])
    csp = make_framer(SPEC, {"style": "csp", "checksum": "none"}, 9, "csp")
    assert csp.encode_request(bytes([9]), b"") == ((2 << 30) | (1 << 25) | (9 << 20) | (9 << 14) | (18 << 8)).to_bytes(4, "big")
    line32 = make_framer(SPEC, {"style": "ascii_line_crc32"}, None, "ascii")
    assert line32.encode_request("ABC") == b"ABC " + b"%08X" % checksums.compute("crc32", b"ABC") + b"\r"


FIELDS = [{"name": "a", "type": "u16"}, {"name": "b", "type": "i24"}, {"name": "f", "bits": [3, 5], "offset": 5}, {"name": "g", "bits": [12, 12], "offset": 5},
          {"name": "c", "type": "f32", "offset": 8}, {"name": "d", "type": "i16[3]"}, {"name": "e", "type": "bytes[4]"}]


@settings(max_examples=60, deadline=None)
@given(a=st.integers(0, 65535), b=st.integers(-(2**23), 2**23 - 1), f=st.integers(0, 7), g=st.integers(0, 1), c=st.floats(width=32, allow_nan=False, allow_infinity=False),
       d=st.lists(st.integers(-32768, 32767), min_size=3, max_size=3), e=st.binary(min_size=4, max_size=4), endian=st.sampled_from(["little", "big"]))
def test_fields_pack_and_unpack(a, b, f, g, c, d, e, endian):
    values = {"a": a, "b": b, "f": f, "g": g, "c": c, "d": d, "e": e}
    block = codec.pack_fields(FIELDS, values, endian)
    assert len(block) == codec.block_size(FIELDS) == 22
    assert codec.unpack_fields(FIELDS, block, endian) == values


@settings(max_examples=60, deadline=None)
@given(raw=st.integers(-32768, 32767), c0=st.floats(-100, 100), c1=st.floats(0.001, 10))
def test_linear_conversion_inverts(raw, c0, c1):
    field = {"name": "x", "type": "i16", "convert": {"kind": "linear", "coefficients": [c0, c1]}}
    assert codec.to_raw(field, codec.to_eng(field, raw)) == raw


def test_bad_types_and_values_are_refused():
    with pytest.raises(codec.CodecError):
        codec.parse_type("u7")
    with pytest.raises(codec.CodecError):
        codec.pack_fields([{"name": "a", "type": "u8"}], {"a": 300})
    with pytest.raises(codec.CodecError):
        codec.unpack_fields([{"name": "a", "type": "u32"}], b"\x00\x01")
