import argparse
import json
import unittest

import pipeline
from motion_tracks import read_tracks


class DefaultTimelineTests(unittest.TestCase):
    def setUp(self):
        self.preset = json.loads(pipeline.DEFAULT_PRESET.read_text(encoding="utf-8"))

    def test_plan_matches_the_full_render_including_the_default_gesture(self):
        for variant, gesture in ((None, "67"), ("bell", "bell"), ("67", "67")):
            with self.subTest(variant=variant):
                args = argparse.Namespace(job="timeline-check", motion="all", lang="ko", variant=variant)
                plan = pipeline.plan(self.preset, args)
                scenes = pipeline.selected_scenes(self.preset, "all", None, variant)
                expected = ["megaphone", gesture, "button", "lightsticks", "head_pat", "glasses_wave"]
                self.assertEqual([motion["id"] for motion in plan["motions"]], expected)
                self.assertEqual(list(dict.fromkeys(scene["motion"] for scene in scenes[:-1])), expected)
                self.assertEqual((scenes[1]["start"], scenes[1]["end"]), (77, 153))

    def test_default_gesture_requires_both_number_overlays(self):
        overlays = self.preset["motions"]["67"]["overlays"]
        self.assertEqual(set(overlays), {"six_hand", "seven_hand"})
        self.assertTrue(all(overlay["required"] for overlay in overlays.values()))

    def test_last_scene_animates_only_the_hand_overlay(self):
        motion = self.preset["motions"]["glasses_wave"]
        self.assertEqual([pose["id"] for pose in motion["poses"]], ["eyes_open"])
        self.assertTrue(motion["overlays"]["wave_glove"]["required"])
        self.assertEqual([layer["asset"] for layer in motion["layers"]["eyes_open"]], ["wave_glove"])

        scene, = pipeline.selected_scenes(self.preset, "glasses_wave", None)
        self.assertEqual(scene["cues"], [[0, "eyes_open"]])
        directory = pipeline.DEFAULT_PRESET.parent
        track = read_tracks(directory / scene["motion_track"], [scene])[scene["start"]]
        self.assertTrue(all(sample == [0, 0, 1, 1, 0] for sample in track["frames"]))
        self.assertEqual(set(track["layer_motion"]), {"wave_glove"})
        hand = track["layer_motion"]["wave_glove"]
        self.assertTrue(all((x, y, alpha) == (0, 0, 1) for x, y, _, alpha in hand))
        self.assertLess(min(angle for _, _, angle, _ in hand), -15)
        self.assertGreater(max(angle for _, _, angle, _ in hand), 15)

        standard_tracks = read_tracks(directory / "lalalala-bounce.json", self.preset["scenes"])
        self.assertNotIn(scene["start"], standard_tracks)
