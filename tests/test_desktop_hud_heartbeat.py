from ultron.server import ultron_brain


def test_only_desktop_workspace_heartbeats_keep_session_alive(monkeypatch):
    monkeypatch.setattr(ultron_brain, "_check", lambda _request: None)
    monkeypatch.setattr(ultron_brain, "_DESKTOP_HUD_HEARTBEAT", 0.0)
    assert ultron_brain.ultron_events(None, client="desktop")["desktop_hud_age"] is None
    ultron_brain.ultron_events(None, client="hud", hud_id="tab")
    assert ultron_brain.ultron_events(None, client="desktop")["desktop_hud_age"] is None
    ultron_brain.ultron_events(None, client="hud", hud_id="workspace", desktop_session=True)
    age = ultron_brain.ultron_events(None, client="desktop")["desktop_hud_age"]
    assert 0 <= age < 5
