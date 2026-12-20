#!/usr/bin/env python3
"""Keep the explicit local-only test lane isolated from release builds."""

from pathlib import Path
import unittest


BUILD = Path(__file__).resolve().parents[1] / "build.sh"


class LocalOnlyBuildModeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.text = BUILD.read_text(encoding="utf-8")

    def test_local_only_requires_no_publish_private_development_mode(self) -> None:
        self.assertIn('LOCAL_ONLY_TEST="${LIBREECHO_LOCAL_ONLY_TEST:-0}"', self.text)
        self.assertIn('[[ $publish_current -eq 0 ]]', self.text)
        self.assertIn('[[ "$PUBLIC_RELEASE_MODE" == 0 ]]', self.text)
        self.assertIn('[[ "$IMAGE_PROFILE" == ota && "$OTA_SIGNING_MODE" == local && "$UPDATE_CHANNEL" == dev', self.text)

    def test_only_source_offer_assembly_is_skipped(self) -> None:
        self.assertIn('if [[ "$FEATURES_ENABLED" == 1 && "$PUBLIC_RELEASE_MODE" != 1 && "$LOCAL_ONLY_TEST" != 1 ]]; then', self.text)
        self.assertIn('if [[ "$FEATURES_ENABLED" == 1 && "$PUBLIC_RELEASE_MODE" != 1 ]]; then\n  USERDATA_TREE=', self.text)

    def test_airplay_skip_is_local_only_and_other_features_remain(self) -> None:
        self.assertIn('LOCAL_ONLY_SKIP_AIRPLAY="${LIBREECHO_LOCAL_ONLY_SKIP_AIRPLAY:-0}"', self.text)
        self.assertIn('[[ "$LOCAL_ONLY_SKIP_AIRPLAY" == 1 && "$LOCAL_ONLY_TEST" != 1 ]]', self.text)
        self.assertIn('feature_builder_args+=(--local-only-skip-airplay)', self.text)
        self.assertIn('feature_verifier_args+=(--local-only-skip-airplay)', self.text)
        self.assertIn('if [[ "$LOCAL_ONLY_SKIP_AIRPLAY" != 1 ]]; then', self.text)
        self.assertIn('''    tts "$TTS_PAYLOAD" "$TTS_FEATURE_MANIFEST"
    wakeword "$WAKE_PAYLOAD" "$WAKE_FEATURE_MANIFEST"
    stt "$STT_PAYLOAD" "$STT_FEATURE_MANIFEST"
    assistant "$ASSISTANT_PAYLOAD" "$ASSISTANT_FEATURE_MANIFEST"''', self.text)

    def test_provenance_marks_local_only_and_missing_offer(self) -> None:
        self.assertGreaterEqual(self.text.count("local_only_test=$LOCAL_ONLY_TEST"), 2)
        self.assertGreaterEqual(self.text.count("source_offer_status="), 2)
        self.assertIn("NOT_GENERATED_LOCAL_ONLY", self.text)
        self.assertIn("NOT_FOR_REDISTRIBUTION_LOCAL_ONLY", self.text)


if __name__ == "__main__":
    unittest.main()
