import unittest
import settings_snapshot as snapshot

class SettingsSnapshotTests(unittest.TestCase):
    def test_explicit_and_missing(self):
        result = snapshot.parse_settings("[Toggles]\ncompact_view=1\nclean_desktop=0\n")
        self.assertEqual(result["compact_view"], "on")
        self.assertEqual(result["clean_desktop"], "off")
        self.assertEqual(result["case_converter"], "missing")

    def test_invalid_is_not_off(self):
        result = snapshot.parse_settings("[Toggles]\ncompact_view=unknown\n")
        self.assertEqual(result["compact_view"], "invalid")

    def test_no_default_or_other_section_leakage(self):
        result = snapshot.parse_settings("[DEFAULT]\ncompact_view=1\n[Private]\nsecret=password\n[Toggles]\nunknown=2\n")
        self.assertEqual(result["compact_view"], "missing")
        self.assertNotIn("secret", result)
        self.assertNotIn("unknown", result)

    def test_compare(self):
        before = snapshot.parse_settings("[Toggles]\ncompact_view=1\n")
        after = snapshot.parse_settings("[Toggles]\ncompact_view=0\n")
        self.assertEqual(snapshot.compare(before, after), {"compact_view": {"before": "on", "after": "off"}})

if __name__ == "__main__":
    unittest.main()
