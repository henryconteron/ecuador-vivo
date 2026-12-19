"""Regression contract for the bounded short-film text compiler."""
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("editorial", Path(__file__).with_name("sync_editorial_shorts.py"))
editorial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(editorial)


class EditorialSyncTests(unittest.TestCase):
    def test_caption_edit_keeps_every_timing_and_identity(self):
        original = '<template><style>.cap-group p{margin:0;max-width:100%}</style><div id="root" data-duration="32" data-width="1080"><p>old</p></div><script>timeline</script></template>'
        actual = editorial.overlay(original, ['A < B & C', 'b', 'c', 'd', 'e'])
        self.assertIn('id="root" data-duration="32" data-width="1080"', actual)
        self.assertIn('id="cap-0-0"', actual)
        self.assertIn('data-start="0.000000" data-duration="4.000000"', actual)
        self.assertIn('<p>A &lt; B &amp; C</p>', actual)
        self.assertIn('text-align:center', actual)

    def test_wrong_scene_count_fails_before_writing(self):
        original = '<div id="root"><p>one</p></div><script>timeline</script>'
        with self.assertRaises(ValueError):
            editorial.overlay(original, ['one', 'two'])

    def test_subtitles_keep_32_seconds_and_five_cuts(self):
        actual = editorial.srt_text(['a', 'b', 'c', 'd', 'e'])
        self.assertEqual(actual.count('-->'), 5)
        self.assertIn('00:00:26,000 --> 00:00:32,000', actual)
        self.assertIn('00:00:04,000 --> 00:00:11,000', actual)

    def test_long_caption_splits_without_changing_scene_boundaries(self):
        text = 'Una primera explicación bastante extensa para leer. Luego aparece la segunda parte y termina dentro de la misma escena.'
        actual = editorial.cues(text, 18, 26)
        self.assertEqual(len(actual), 2)
        self.assertEqual(actual[0][0], 18)
        self.assertEqual(actual[-1][1], 26)
        self.assertEqual(actual[0][1], actual[1][0])
        self.assertEqual(' '.join(c[2] for c in actual), text)


if __name__ == '__main__':
    unittest.main()
