"""Run with:  python -m pytest tests   (no window, phone or network needed)"""

import os
import queue
import sys
import threading
import time

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from spoofer import bookmarks, device, geo, tracks  # noqa: E402
from spoofer.ui.roam import RoamMixin  # noqa: E402


def test_tracks_cross_the_antimeridian_the_short_way():
    center = (-16.5, 179.999)
    track, _ = tracks.build_geofence_track(center, 150, [40], 2, 0, 150)
    assert all(-180 <= lon <= 180 and geo.haversine_m(center, (lat, lon)) < 400 for lat, lon in track)
    assert all(-180 <= geo.random_point_near(center, 300)[1] <= 180 for _ in range(200))


@pytest.mark.parametrize("content, loaded", [
    ('[1, {"name": "a", "lat": 1, "lon": 2}]', 1),
    ('[{"name": "a", "lat": "1", "lon": 2}]', 0),
    ("null", None),
    ("{bad", None),
])
def test_bad_bookmarks_are_kept_and_do_not_crash(tmp_path, monkeypatch, content, loaded):
    path = tmp_path / "bookmarks.json"
    path.write_text(content, encoding="utf-8")
    monkeypatch.setattr(bookmarks, "BOOKMARKS_PATH", str(path))
    if loaded is None:
        with pytest.raises(ValueError):  # the app shows a warning for this
            bookmarks.load_bookmarks()
    else:
        assert len(bookmarks.load_bookmarks()) == loaded
    assert (tmp_path / "bookmarks.json.bad").read_text(encoding="utf-8") == content


class Roamer(RoamMixin):
    """RoamMixin without a window: a live session with a two-point track, fully played."""

    def __init__(self):
        self.sent, self.jobs = [], []
        self.pm = self
        self.roam_lock, self.live_ready = threading.Lock(), threading.Event()
        self.roam_track, self.roam_done = [(1.0, 2.0), (3.0, 4.0)], 2
        self.roam_lap, self.roam_marks, self.roam_on_finish, self.roam_step = None, {}, None, ""

    def send(self, text):
        self.sent.append(text)
        return True


def test_reconnect_resends_the_held_point():
    r = Roamer()
    r._live_line(device.LIVE_READY)
    r._tick()
    assert r.sent == ["3.0000000 4.0000000"] and r.roam_done == 2


def test_stop_discards_a_route_still_being_replanned():
    r = Roamer()
    r.roam_waypoints = [("a", 1.0, 2.0), ("b", 3.0, 4.0)]
    r.roam_done, r.session_id, r.roam_sid, r._edit_seq, r.roam_paused = 1, 1, 1, 0, False
    r.roam_plan = {"kind": "Route", "ends": [(0, r.roam_waypoints[0]), (1, r.roam_waypoints[1])]}
    r._roam_speed, r._roam_profile = lambda: 5.0, lambda: "routed-foot"
    r.roam_loop_var = r.roam_roads_var = type("Var", (), {"get": lambda self: False})()
    r.run_in_background = lambda work, done, fail: r.jobs.append(done)
    r._splice_route = lambda *a: pytest.fail("stale re-plan was applied")
    r._fill_coords = r._draw_route = r._log = lambda *a, **k: None
    r._apply_live_edit()
    r.stop_roam()
    r.jobs[0](([(1.0, 2.0), (9.0, 9.0)], [], None))
    assert not r.roam_paused and r.roam_track == [(1.0, 2.0)]


class FakeProc:
    """A `set` process that takes a moment to exit after ENTER, like the real one."""

    def __init__(self, args):
        self.args, self.exited = args, threading.Event()
        self.stdin = self.stdout = self.stderr = self

    def write(self, _text):
        threading.Timer(0.3, self.exited.set).start()

    def poll(self):
        return 0 if self.exited.is_set() else None

    def wait(self, timeout=None):
        self.exited.wait(timeout)
        return 0

    def readline(self):
        return ""

    def flush(self):
        pass

    def close(self):
        pass


@pytest.mark.parametrize("overtake, alive", [("set", ["set3"]), ("clear", [])])
def test_an_overtaken_start_never_comes_alive(overtake, alive):
    pm, spawned = device.ProcessManager(queue.Queue()), []

    def spawn(args):
        proc = FakeProc(args)
        spawned.append(proc)
        if args == ["clear"]:
            proc.exited.set()
        return proc

    pm._spawn = spawn
    pm.run(["set1"], "set", persistent=True)
    time.sleep(0.1)
    pm.run(["set2"], "set", persistent=True)  # spends 0.3 s stopping set1
    time.sleep(0.05)
    if overtake == "set":
        pm.run(["set3"], "set", persistent=True)
    else:
        pm.stop_active_async(then=lambda: pm.run(["clear"], "clear"))
    time.sleep(1)
    assert [p.args[0] for p in spawned if not p.exited.is_set()] == alive
