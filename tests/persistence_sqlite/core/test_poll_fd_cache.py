"""Descriptor samples are shared under normal load, not across fresh probes."""
from types import SimpleNamespace

from persistence.sqlite._state import readpool


def test_fd_sample_expires_and_pressure_recovers_promptly(monkeypatch):
    now = 100.0
    counts = iter([10, 11, 250, 10])
    monkeypatch.setattr(readpool, "time", SimpleNamespace(monotonic=lambda: now))
    monkeypatch.setattr(readpool, "_fd_usage_cache", (0.0, None))
    monkeypatch.setattr(readpool, "_fd_soft_limit", lambda: 256)
    monkeypatch.setattr(readpool, "_open_fd_count", lambda: next(counts))
    assert readpool._fd_headroom_ok()
    now += 1
    assert readpool._fd_headroom_ok()
    assert readpool._fd_usage_cache[1] == 10
    now += 1
    assert readpool._fd_headroom_ok()
    assert readpool._fd_usage_cache[1] == 11
    assert not readpool._fd_headroom_ok(fresh=True)
    now += 0.25
    assert readpool._fd_headroom_ok()
