"""Kiểm thử lập kế hoạch chia đoạn audio (chống mất nội dung ở ranh giới)."""

import unittest

from bienban.audio import plan_chunks


class TestPlanChunks(unittest.TestCase):
    def test_short_audio_is_single_chunk(self):
        chunks = plan_chunks(total_seconds=120, chunk_seconds=600, overlap_seconds=5)
        self.assertEqual(len(chunks), 1)
        self.assertEqual((chunks[0].start, chunks[0].end), (0, 120))

    def test_two_hour_audio_covers_whole_timeline(self):
        chunks = plan_chunks(total_seconds=7200, chunk_seconds=600, overlap_seconds=5)
        self.assertEqual(chunks[0].start, 0)
        self.assertEqual(chunks[-1].end, 7200)

    def test_no_gap_between_consecutive_chunks(self):
        chunks = plan_chunks(total_seconds=7200, chunk_seconds=600, overlap_seconds=5)
        for previous, following in zip(chunks, chunks[1:]):
            self.assertLessEqual(following.start, previous.end)

    def test_chunks_overlap_by_requested_amount(self):
        chunks = plan_chunks(total_seconds=7200, chunk_seconds=600, overlap_seconds=5)
        for previous, following in zip(chunks, chunks[1:]):
            self.assertAlmostEqual(previous.end - following.start, 5)

    def test_no_chunk_exceeds_chunk_seconds(self):
        for chunk in plan_chunks(total_seconds=7200, chunk_seconds=600, overlap_seconds=5):
            self.assertLessEqual(chunk.end - chunk.start, 600)

    def test_zero_overlap_is_allowed(self):
        chunks = plan_chunks(total_seconds=1300, chunk_seconds=600, overlap_seconds=0)
        self.assertEqual([(c.start, c.end) for c in chunks], [(0, 600), (600, 1200), (1200, 1300)])

    def test_rejects_invalid_arguments(self):
        for total, chunk, overlap in ((7200, 600, 600), (7200, 600, -1), (7200, 0, 0), (-1, 600, 0)):
            with self.subTest(total=total, chunk=chunk, overlap=overlap):
                with self.assertRaises(ValueError):
                    plan_chunks(total_seconds=total, chunk_seconds=chunk, overlap_seconds=overlap)

    def test_zero_length_audio_yields_no_chunks(self):
        self.assertEqual(plan_chunks(total_seconds=0, chunk_seconds=600, overlap_seconds=5), [])


if __name__ == "__main__":
    unittest.main()
