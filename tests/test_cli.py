import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from chunker import main

SAMPLE = 'First sentence here. Second sentence follows. Third one closes it.'


class MainTest(unittest.TestCase):
    def test_writes_plain_chunks(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'notes.txt'
            source.write_text(SAMPLE, encoding='utf-8')
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = main([str(source), '--size', '40', '--overlap', '5'])
            self.assertEqual(code, 0)
            self.assertIn('First sentence here.', buffer.getvalue())

    def test_json_mode_emits_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'notes.txt'
            source.write_text(SAMPLE, encoding='utf-8')
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = main([str(source), '--json', '--size', '40', '--overlap', '5'])
            self.assertEqual(code, 0)
            records = json.loads(buffer.getvalue())
            self.assertEqual(records[0]['index'], 0)
            self.assertIn('text', records[0])

    def test_output_file_receives_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'notes.txt'
            target = Path(tmp) / 'chunks.txt'
            source.write_text(SAMPLE, encoding='utf-8')
            code = main([str(source), '--output', str(target)])
            self.assertEqual(code, 0)
            self.assertTrue(target.read_text(encoding='utf-8').strip())

    def test_missing_file_returns_one(self):
        buffer = io.StringIO()
        with redirect_stderr(buffer):
            code = main(['/no/such/file.txt'])
        self.assertEqual(code, 1)
        self.assertIn('chunker:', buffer.getvalue())

    def test_bad_overlap_returns_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'notes.txt'
            source.write_text(SAMPLE, encoding='utf-8')
            buffer = io.StringIO()
            with redirect_stderr(buffer):
                code = main([str(source), '--size', '100', '--overlap', '100'])
            self.assertEqual(code, 2)
            self.assertIn('overlap', buffer.getvalue())


if __name__ == '__main__':
    unittest.main()
