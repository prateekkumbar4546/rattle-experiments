"""Decode exactly one CSV field, without a separator or record terminator."""


def parse_field(field: bytes) -> bytes | None:
    """Return decoded bytes (including b''), or None for invalid syntax.

    The result fits in len(field) bytes. The Rattle version writes that
    prefix to a caller-provided buffer rather than allocating a new one.
    """
    if not field.startswith(b'"'):
        if any(byte in b'",\r\n' for byte in field):
            return None
        return field

    decoded = bytearray()
    i = 1
    while i < len(field):
        byte = field[i]
        i += 1
        if byte == ord('"'):
            if i == len(field):
                return bytes(decoded)
            if field[i] != ord('"'):
                return None
            i += 1
        decoded.append(byte)
    return None  # No closing quote.
