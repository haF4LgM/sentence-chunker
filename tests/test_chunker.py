import unittest

from chunker import chunk_text, split_sentences

SAMPLE = (
    'The eval harness ran 42 prompts overnight. '
    'Every response was logged to sqlite. '
    'Dr. Chen reviewed the failures on Monday. '
    'Most misses came from truncated context.'
)


class SplitSentencesTest(unittest.TestCase):
    def test_counts_sentences(self):
        self.assertEqual(len(split_sentences(SAMPLE)), 4)

    def test_keeps_abbreviations(self):
        spans = split_sentences('Dr. Chen shipped the patch. It passed.')
        self.assertEqual(len(spans), 2)

    def test_ignores_blank_text(self):
        self.assertEqual(split_sentences('   \n  '), [])

    def test_offsets_match_text(self):
        text = 'One. Two.'
        spans = split_sentences(text)
        self.assertEqual([text[a:b] for a, b in spans], ['One.', 'Two.'])


class ChunkTextTest(unittest.TestCase):
    def test_chunks_stay_within_size(self):
        for chunk in chunk_text(SAMPLE, size=60, overlap=10):
            self.assertLessEqual(len(chunk.text), 60)

    def test_first_chunk_stops_at_sentence_end(self):
        chunks = chunk_text(SAMPLE, size=60, overlap=20)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(chunks[0].text.endswith('.'))

    def test_long_sentence_is_hard_split(self):
        chunks = chunk_text('word ' * 80, size=50, overlap=10)
        self.assertTrue(chunks)
        self.assertTrue(all(len(chunk.text) <= 50 for chunk in chunks))

    def test_indexes_are_sequential(self):
        chunks = chunk_text(SAMPLE, size=45, overlap=5)
        self.assertEqual([c.index for c in chunks], list(range(len(chunks))))

    def test_offsets_slice_back_to_text(self):
        for chunk in chunk_text(SAMPLE, size=70, overlap=15):
            self.assertEqual(SAMPLE[chunk.start:chunk.end], chunk.text)

    def test_empty_text_yields_no_chunks(self):
        self.assertEqual(chunk_text(''), [])

    def test_rejects_overlap_equal_to_size(self):
        with self.assertRaises(ValueError):
            chunk_text(SAMPLE, size=100, overlap=100)

    def test_rejects_zero_size(self):
        with self.assertRaises(ValueError):
            chunk_text(SAMPLE, size=0)


if __name__ == '__main__':
    unittest.main()
