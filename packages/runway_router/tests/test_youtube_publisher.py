"""Unit tests for Runway Zero automated YouTube publisher."""

from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from core.youtube_publisher import (
    YouTubeCredentialsError,
    build_video_metadata,
    get_ep01_specs,
    load_oauth_env,
)


class TestYouTubePublisher(unittest.TestCase):
    def test_ep01_specs_point_to_existing_rendered_files(self) -> None:
        specs = get_ep01_specs(privacy="private")
        self.assertEqual(len(specs), 2)
        for s in specs:
            self.assertTrue(s.video_path.exists(), f"Missing {s.video_path}")
            meta = build_video_metadata(s)
            self.assertEqual(meta["status"]["privacyStatus"], "private")
            self.assertTrue(meta["status"]["containsSyntheticMedia"])
            self.assertLessEqual(len(meta["snippet"]["title"]), 100)
        self.assertIsNotNone(specs[0].thumbnail_path)
        self.assertTrue(specs[0].thumbnail_path.exists())

    def test_missing_oauth_env_raises_clean_error(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(YouTubeCredentialsError):
                load_oauth_env()


if __name__ == "__main__":
    unittest.main()
