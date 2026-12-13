# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Rouzax
from unittest.mock import MagicMock, patch

from resources.lib import service_main


def _monitor(waits):
    """A Monitor whose waitForAbort answers from `waits` in turn."""
    monitor = MagicMock()
    monitor.abortRequested.return_value = False
    monitor.waitForAbort.side_effect = waits
    return monitor


def test_ticks_until_kodi_exits_then_cleans_up():
    player = MagicMock()
    player.get_tick_interval_ms.return_value = 250
    monitor = _monitor([False, False, True])
    with patch("resources.lib.log.init"), patch("resources.lib.log.info"), \
            patch("resources.lib.player.ChapterPlayer", return_value=player), \
            patch("resources.lib.player.ChapterMonitor", return_value=monitor):
        service_main.main()
    assert player.tick.call_count == 3
    monitor.waitForAbort.assert_called_with(0.25)
    player.cleanup.assert_called_once_with()


def test_failed_start_waits_for_kodi_to_exit_without_ticking():
    fallback = _monitor([False, True])
    with patch("resources.lib.log.init"), patch("resources.lib.log.info"), \
            patch("resources.lib.player.ChapterPlayer", side_effect=RuntimeError("boom")), \
            patch.object(service_main.xbmc, "Monitor", return_value=fallback), \
            patch.object(service_main.xbmc, "log") as kodi_log:
        service_main.main()
    assert fallback.waitForAbort.call_count == 2
    assert "boom" in kodi_log.call_args_list[0].args[0]
