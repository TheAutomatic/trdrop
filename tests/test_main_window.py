"""Tests for MainWindow GUI parameter wiring."""

from __future__ import annotations

import sys

import pytest
from PyQt6.QtWidgets import QApplication

from trdrop.gui.main_window import MainWindow

pytestmark = pytest.mark.gui


@pytest.fixture
def qapp() -> QApplication:
    """Create or reuse QApplication for widget tests."""
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    assert isinstance(app, QApplication)
    return app


def test_frametime_checkbox_defaults_to_visible(qapp: QApplication) -> None:
    """Frametime checkbox mirrors the default preset."""
    window = MainWindow()

    assert window._frametime_cb.isChecked() is True
    assert window._preset_config.rendering.frametime_plot.visible is True

    window.close()


def test_profile_checkbox_defaults_to_visible(qapp: QApplication) -> None:
    """Profile checkbox defaults to enabled."""
    window = MainWindow()

    assert window._profile_cb.isChecked() is True

    window.close()


def test_frametime_checkbox_updates_preset(qapp: QApplication) -> None:
    """Toggling frametime checkbox updates preset config."""
    window = MainWindow()

    window._frametime_cb.setChecked(True)
    assert window._preset_config.rendering.frametime_plot.visible is True

    window._frametime_cb.setChecked(False)
    assert window._preset_config.rendering.frametime_plot.visible is False

    window.close()


def test_threshold_spinbox_disabled_while_processing(qapp: QApplication) -> None:
    """Duplicate threshold spinbox must be disabled once processing starts."""
    from trdrop.engine import EngineState

    window = MainWindow()
    assert window._thresh_spinbox.isEnabled() is True

    window._engine._state = EngineState.PROCESSING
    window._update_controls()
    assert window._thresh_spinbox.isEnabled() is False

    window._engine._state = EngineState.READY
    window._update_controls()
    assert window._thresh_spinbox.isEnabled() is True

    window.close()


def test_progress_with_unknown_total_frames_has_no_negative_eta(
    qapp: QApplication,
) -> None:
    """Unknown total frame count (total=0, e.g. MKV) should not display negative ETA."""
    import time

    window = MainWindow()
    window._processing_start_time = time.time() - 2.0
    window._on_progress(120, 0)

    text = window._progress_label.text()
    assert "ETA: -" not in text
    assert "120" in text

    window.close()


def test_add_video_ignored_while_processing(
    qapp: QApplication, tmp_path,
) -> None:
    """Adding or dropping videos during PROCESSING must not abort the active job."""
    from trdrop.engine import EngineState

    dummy = tmp_path / "clip.mp4"
    dummy.write_bytes(b"")

    window = MainWindow()
    window._engine._state = EngineState.PROCESSING
    window._add_video(dummy)

    assert window._pending_videos == []
    assert window._engine.state == EngineState.PROCESSING

    window.close()
