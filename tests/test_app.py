"""Test suite for the Holy Rosary app.

Run with:  QT_QPA_PLATFORM=offscreen python3 -m unittest discover -s tests -v

Every test drives the real window code, so a failure here is something a person using the app
would see. The settings file is redirected to a temporary directory, so a run never touches the
real ~/.config/rosary-app/state.json.
"""
import json
import os
import re
import sys
import tempfile
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["XDG_CONFIG_HOME"] = tempfile.mkdtemp(prefix="rosary-test-")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication  # noqa: E402  (after the env is set)
from rosary_app import main as M  # noqa: E402

APP = QApplication.instance() or QApplication([])
SETS = ("joyful", "luminous", "sorrowful", "glorious", "mercy")


def pump():
    from PySide6.QtCore import QEventLoop
    for _ in range(3):
        APP.processEvents(QEventLoop.AllEvents, 50)


def window(width=1100, height=1000):
    w = M.Window()
    w.resize(width, height)
    w.show()
    pump()
    return w


class Translations(unittest.TestCase):
    def test_same_keys_in_both_languages(self):
        en, ar = set(M.I18N["en"]), set(M.I18N["ar"])
        self.assertEqual(en - ar, set())
        self.assertEqual(ar - en, set())

    def test_same_prayers_in_both_languages(self):
        # the English side has three prayers the Arabic side does not (the page's two Divine Mercy
        # prayers and the final prayer), and Arabic has none of its own
        extra = set(M.I18N["en"]["t"]) - set(M.I18N["ar"]["t"])
        self.assertEqual(extra, {"finalPrayer", "mercyClose", "mercyOpening"})
        self.assertEqual(set(M.I18N["ar"]["t"]) - set(M.I18N["en"]["t"]), set())

    def test_no_empty_prayer_text(self):
        for lang in ("en", "ar"):
            for key, text in M.I18N[lang]["t"].items():
                if key == "pope":
                    continue   # said as the heading alone, on purpose (his instruction, 22 Dec 2026)
                self.assertTrue(text.strip(), f"{lang}/{key} is empty")

    def test_every_step_has_a_heading_and_a_text(self):
        for lang in ("en", "ar"):
            for kind in SETS:
                for i, step in enumerate(M.build(kind, lang)):
                    self.assertIn(step["k"], M.I18N[lang]["k"], f"{lang}/{kind}/{i}")
                    self.assertIn(step["txt"], M.I18N[lang]["t"], f"{lang}/{kind}/{i}")


class StepLists(unittest.TestCase):
    def test_step_counts(self):
        for lang in ("en", "ar"):
            for kind in ("joyful", "luminous", "sorrowful", "glorious"):
                self.assertEqual(len(M.build(kind, lang)), 89, f"{lang}/{kind}")
            self.assertEqual(len(M.build("mercy", "en")), 66)
            self.assertEqual(len(M.build("mercy", "ar")), 64)   # the Arabic chaplet is unchanged

    def test_bead_positions_are_on_the_rosary(self):
        for lang in ("en", "ar"):
            for kind in SETS:
                for step in M.build(kind, lang):
                    self.assertTrue(0 <= step["pos"] <= 59, f"{lang}/{kind}/{step}")

    def test_each_decade_has_ten_hail_marys_then_glory_and_fatima(self):
        for lang in ("en", "ar"):
            steps = M.build("joyful", lang)
            for dec in range(1, 6):
                beads = [s["bead"] for s in steps if s["k"] == "hail" and s.get("dec") == dec]
                self.assertEqual(beads, list(range(1, 11)), f"{lang} decade {dec}")
                kinds = [s["k"] for s in steps if s.get("dec") == dec and s["k"] in ("glory", "fatima")]
                self.assertEqual(kinds, ["glory", "fatima"], f"{lang} decade {dec}")

    def test_arabic_citations_are_drawn_exactly_as_stored(self):
        # Nothing is injected at display time: an Arabic reader reads the line from the right, so a
        # verse range must be left to bidi (the smaller number ends up on the right) or it reads
        # backwards on screen. His report on 3.50, 22 Dec 2026.
        for key in (f"{p}{i}" for p in ("mys", "lum", "sor", "glo") for i in range(1, 6)):
            text = M.I18N["ar"]["t"][key]
            self.assertEqual(M.display_text(text, key, "ar"), text, key)
            self.assertNotIn("\u2066", text, key)
            self.assertNotIn("\u2069", text, key)


class LanguageSwitch(unittest.TestCase):
    def test_switching_mid_prayer_keeps_the_same_prayer(self):
        w = window()
        for kind in SETS:
            for start_lang, other in (("ar", "en"), ("en", "ar")):
                w.lang = start_lang
                w.start(kind)
                pump()
                for i in range(len(w.steps)):
                    w.i = i
                    w.pray()
                    pump()
                    before = M.step_sig(w.steps[w.i])
                    w.set_lang(other)
                    pump()
                    after = w.steps[w.i] if w.i < len(w.steps) else None
                    if after is None:
                        continue
                    # a prayer that exists in the other language must be the same one; a prayer that
                    # only one language has (the Arabic versicle, the English final prayer) falls back
                    # to the nearest step on the same bead
                    if before[0] in {s["k"] for s in M.build(kind, other)}:
                        self.assertEqual(M.step_sig(after), before,
                                         f"{start_lang}->{other} {kind} step {i}")
                    w.set_lang(start_lang)
                    pump()

    def test_language_is_remembered(self):
        w = window()
        w.set_lang("ar")
        self.assertEqual(M.load_state().get("lang"), "ar")
        self.assertEqual(window().lang, "ar")
        w.set_lang("en")


class SaveAndResume(unittest.TestCase):
    def setUp(self):
        M.save_state(progress=None)

    def test_save_and_resume_same_place(self):
        w = window()
        w.lang = "en"
        w.start("joyful")
        w.i = 17
        w.pray()
        pump()
        M.save_state(progress={"set": "joyful", "i": 17, "lang": "en"})
        w.home()
        pump()
        self.assertEqual(w.saved_progress(), ("joyful", 17))
        w.resume(w.saved_progress())
        pump()
        self.assertEqual(w.i, 17)

    def test_resume_after_switching_language(self):
        w = window()
        w.lang = "ar"
        w.start("mercy")
        w.i = 30
        w.pray()
        pump()
        sig = M.step_sig(w.steps[30])
        M.save_state(progress={"set": "mercy", "i": 30, "lang": "ar"})
        w.set_lang("en")
        w.home()
        pump()
        got = w.saved_progress()
        self.assertIsNotNone(got, "the saved place must survive a language switch")
        w.resume(got)
        pump()
        self.assertEqual(M.step_sig(w.steps[w.i]), sig)

    def test_corrupt_state_file(self):
        path = M.STATE_FILE
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{not json", "utf-8")
        self.assertEqual(M.load_state(), {})
        M.save_state(lang="en")
        self.assertEqual(M.load_state().get("lang"), "en")

    def test_impossible_saved_places_are_ignored(self):
        w = window()
        w.lang = "ar"
        for bad in ({"set": "nope", "i": 3}, {"set": "joyful", "i": 9999}, {"set": "mercy", "i": 65}):
            M.save_state(progress=bad)
            w.home()
            pump()
            self.assertIsNone(w.saved_progress(), bad)
        M.save_state(progress=None)

    def test_finishing_a_prayer_clears_the_saved_place(self):
        w = window()
        w.start("joyful")
        M.save_state(progress={"set": "joyful", "i": 20, "lang": "en"})
        w.i = len(w.steps)
        w.pray()
        pump()
        self.assertIsNone(M.load_state().get("progress"))
        w.home()
        pump()
        self.assertIsNone(w.saved_progress())

    def test_starting_a_prayer_clears_the_old_place(self):
        M.save_state(progress={"set": "joyful", "i": 20, "lang": "en"})
        w = window()
        w.start("sorrowful")
        self.assertIsNone(M.load_state().get("progress"))


class Navigation(unittest.TestCase):
    def setUp(self):
        M.save_state(progress=None)
        self.w = window()
        self.w.start("joyful")
        pump()

    def test_previous_on_the_first_step(self):
        self.w.prev()
        self.assertEqual(self.w.i, 0)

    def test_next_through_to_the_end(self):
        for _ in range(len(self.w.steps)):
            self.w.next()
        pump()
        self.assertEqual(self.w.i, len(self.w.steps))
        self.w.next()   # harmless on the done screen
        pump()
        self.assertEqual(self.w.mode, "pray")

    def test_jump_to_a_bead_and_undo(self):
        self.w.i = 0
        self.w.pray()
        pump()
        self.w.jump_to_bead(16)
        pump()
        self.assertEqual(self.w.steps[self.w.i]["pos"], 16)
        jumped = self.w.i
        self.w.undo_jump()
        pump()
        self.assertEqual(self.w.i, 0)
        self.w.jump_to_bead(16)
        pump()
        self.w.expire_undo(self.w.undo_token)
        pump()
        self.assertEqual(self.w.i, jumped, "the jump must stay when the undo expires")

    def test_jump_to_the_bead_already_on(self):
        self.w.i = 5
        self.w.pray()
        pump()
        self.w.jump_to_bead(self.w.steps[5]["pos"])
        self.assertEqual(self.w.i, 5)

    def test_reset(self):
        self.w.i = 20
        self.w.pray()
        pump()
        self.w.i = 0
        self.w.pray()
        pump()
        self.assertEqual(self.w.i, 0)


class DayOfWeek(unittest.TestCase):
    def test_mysteries_for_each_day(self):
        expected = {0: "glorious", 1: "joyful", 2: "sorrowful", 3: "glorious",
                    4: "luminous", 5: "sorrowful", 6: "joyful"}
        for day, kind in expected.items():
            self.assertEqual(M.BY_DAY[day], kind, f"weekday {day}")


class Layout(unittest.TestCase):
    """The prayer text must fit the box at the smallest window the app allows, in both languages."""

    def test_prayer_text_fits_at_minimum_size(self):
        w = window(700, 640)
        w.resize(w.minimumWidth(), w.minimumHeight())
        pump()
        for lang in ("en", "ar"):
            for kind in SETS:
                w.lang = lang
                w.set = kind
                w.mode = "pray"
                w.steps = M.build(kind, lang)
                for i in range(len(w.steps)):
                    w.i = i
                    w.pray()
                    pump()
                    for lab in w.card.findChildren(M.FitLabel):
                        if not lab.isVisible():
                            continue
                        self.assertGreaterEqual(lab.width(), 50)
                        self.assertTrue(lab.fits(lab._px, lab.width(), lab.height()),
                                        f"{lang}/{kind}/{i}: {lab._px}px still clips")

    def test_home_lists_do_not_wrap(self):
        w = window()
        for lang in ("en", "ar"):
            for kind in ("joyful", "luminous", "sorrowful", "glorious"):
                w.lang = lang
                w.set = kind
                w.refresh()
                pump()
                from PySide6.QtWidgets import QLabel
                for lab in w.card.findChildren(QLabel):
                    if lab.text() in M.I18N[lang]["mysteries"][kind]:
                        self.assertEqual(lab.height(), lab.fontMetrics().height(),
                                         f"{lang}/{kind}: '{lab.text()}' wraps to two lines")


class Identity(unittest.TestCase):
    def test_pseudonym_and_contact(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, "build_deb.sh"), encoding="utf-8") as fh:
            control = fh.read()
        self.assertIn("Silent Elia <neocairoan@gmail.com>", control)

    def test_no_real_name_in_the_tree(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        for base, _dirs, files in os.walk(root):
            if ".git" in base:
                continue
            for name in files:
                if not name.endswith((".py", ".json", ".md", ".sh", ".yaml", ".txt", ".desktop")):
                    continue
                with open(os.path.join(base, name), encoding="utf-8", errors="ignore") as fh:
                    text = fh.read()
                # the real first and last name must never appear in anything shipped
                self.assertNotIn("Abdal" + "lah", text, name)
                self.assertNotIn("Sad" + "ek", text, name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
