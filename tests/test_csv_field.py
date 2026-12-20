"""Properties for one CSV field, using only the Python standard library."""

import csv
import io
import itertools
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "reference"))

from csv_field import parse_field  # noqa: E402


class CSVFieldTests(unittest.TestCase):
    def test_boundaries(self):
        for field, expected in [
            (b"", b""), (b'""', b""), (b'""""', b'"'),
            (b'"a,""b"""', b'a,"b"'), (b'"a\r\nb"', b"a\r\nb"),
            (b" a ", b" a "), (b"\x00\xff", b"\x00\xff"),
        ]:
            self.assertEqual(parse_field(field), expected, field)

    def test_rejects_partial_fields_and_extra_data(self):
        for field in (b'"', b'"""', b'"a""', b'"a"b', b'aa"b', b'"a",b',
                      b"a,b", b"b\n", b"b\r", b'"a" '):
            self.assertIsNone(parse_field(field), field)

    def test_all_short_fields(self):
        # Independent grammar: the inside of a quoted field must contain
        # only pairs of quotes. Exhaust every short prefix, including EOF.
        for size in range(7):
            for symbols in itertools.product(b'a",\r\n', repeat=size):
                field = bytes(symbols)
                if len(field) >= 2 and field.startswith(b'"') and field.endswith(b'"'):
                    inner = field[1:-1]
                    valid = b'"' not in inner.replace(b'""', b"")
                    expected = inner.replace(b'""', b'"') if valid else None
                else:
                    expected = None if field.strip(b"a") else field
                self.assertEqual(parse_field(field), expected, field)

    def test_csv_writer_round_trip(self):
        rng = random.Random(42)
        for quoting in (csv.QUOTE_MINIMAL, csv.QUOTE_ALL):
            for _ in range(1000):
                value = "".join(rng.choices('ab ,"\r\né🌱', k=rng.randrange(65)))
                output = io.StringIO(newline="")
                csv.writer(output, quoting=quoting).writerow([value])
                field = output.getvalue().removesuffix("\r\n").encode()
                self.assertEqual(parse_field(field), value.encode(), field)
                self.assertLessEqual(len(value.encode()), len(field))


if __name__ == "__main__":
    unittest.main()
