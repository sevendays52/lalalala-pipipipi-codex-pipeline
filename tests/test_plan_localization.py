import argparse
import json
import unittest

import pipeline


class PlanLocalizationTests(unittest.TestCase):
    def setUp(self):
        self.preset = json.loads(pipeline.DEFAULT_PRESET.read_text(encoding="utf-8"))

    def plan(self, motion, language):
        args = argparse.Namespace(job="localization-check", motion=motion, lang=language)
        return pipeline.plan(self.preset, args)

    def test_translations_cover_each_motion_and_preserve_machine_fields(self):
        for name in self.preset["motions"]:
            original = self.plan(name, "ko")
            for language in ("en", "ja", "zh-CN"):
                with self.subTest(motion=name, language=language):
                    localized = self.plan(name, language)
                    for field in ("style", "character_design"):
                        self.assertNotEqual(localized[field], original[field])
                        localized[field] = original[field]

                    motion = localized["motions"][0]
                    expected = original["motions"][0]
                    self.assertNotEqual(motion["direction"], expected["direction"])
                    motion["direction"] = expected["direction"]
                    for pose, base_pose in zip(motion["poses"], expected["poses"]):
                        self.assertNotEqual(pose["description"], base_pose["description"])
                        pose["description"] = base_pose["description"]
                    for overlay, base_overlay in zip(motion["overlays"], expected["overlays"]):
                        self.assertNotEqual(overlay["direction"], base_overlay["direction"])
                        overlay["direction"] = base_overlay["direction"]

                    self.assertEqual(localized, original)

    def test_custom_directions_survive_language_selection(self):
        button = self.preset["motions"]["button"]
        button["direction"] = "Keep the base and hand separated."
        button["overlays"]["press_highlight"]["direction"] = "Use a pale blue highlight."

        motion = self.plan("button", "ja")["motions"][0]
        self.assertEqual(motion["direction"], button["direction"])
        self.assertEqual(motion["overlays"][0]["direction"], button["overlays"]["press_highlight"]["direction"])
        self.assertNotEqual(motion["poses"][0]["description"], button["poses"][0]["description"])
