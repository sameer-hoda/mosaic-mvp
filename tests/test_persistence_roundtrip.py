"""Round-trip proof: every persisted table reads back what was written."""

import json
import os
import sqlite3

from hermes_bot import draft as dr
from hermes_bot import store as st


def _db(tmp_path, monkeypatch):
    monkeypatch.setenv("MOSAIC_DATA_DIR", str(tmp_path))
    c = st.connect()
    st.init_db(c)
    return c


def test_draft_refs_round_trip(tmp_path, monkeypatch):
    c = _db(tmp_path, monkeypatch)
    try:
        refs = dr.remember_options(
            c, "7", "1@g.us", "Chat", [{"label": "A", "text": "Go now"}])
        assert refs == ["7A"]
        got = dr.lookup_option(c, "7A")
        assert got["chat_jid"] == "1@g.us" and got["text"] == "Go now"
        assert got["chat_name"] == "Chat"
        assert dr.lookup_option(c, "nope") is None
    finally:
        c.close()


def test_drafts_prune_only_targets_sent(tmp_path, monkeypatch):
    from hermes_bot import hardening
    c = _db(tmp_path, monkeypatch)
    try:
        st.save_draft(c, "1@g.us", "unsent text", now=1000.0)
        hardening.prune_retention(c, days=30, now=10 ** 12)
        n = c.execute("SELECT count(*) FROM drafts").fetchone()[0]
        assert n == 1
    finally:
        c.close()


def test_outbox_attempts_then_drops_without_send(tmp_path, monkeypatch):
    from hermes_bot import sender
    import hermes_bot.config as cfg
    monkeypatch.setattr(cfg, "HERMES_DB_PATH", str(tmp_path / "hermes.db"))
    monkeypatch.setenv("BRIDGE_URL", "http://127.0.0.1:9")
    monkeypatch.setenv("MOSAIC_BRIDGE_TOKEN", "t")
    db = sender._get_outbox_db()
    try:
        db.execute("INSERT INTO outbox (jid, text, queued_at) VALUES (?,?,?)",
                   ("919999999999@s.whatsapp.net", "hi", 1.0))
        db.commit()
        sender.flush_pending()
        sender.flush_pending()
        sender.flush_pending()
        left = db.execute("SELECT count(*) FROM outbox").fetchone()[0]
        assert left == 0
    finally:
        db.close()


def test_mute_list_survives_reload(tmp_path):
    from hermes_bot.slash import MuteStore
    path = str(tmp_path / "muted.json")
    m = MuteStore(path=path)
    m.mute("1@g.us")
    assert m.is_muted("1@g.us")
    assert json.load(open(path)) == ["1@g.us"]
    m2 = MuteStore(path=path)
    assert m2.is_muted("1@g.us")
    m2.unmute("1@g.us")
    assert not MuteStore(path=path).is_muted("1@g.us")


def test_item_full_row_round_trip(tmp_path, monkeypatch):
    c = _db(tmp_path, monkeypatch)
    try:
        item = {"id": "abc", "chat_jid": "1@g.us", "kind": "blocker",
                "what": "Unblock the release", "context": "thread ctx",
                "owner": "Sam", "requester": "Asha", "due": "Friday",
                "status": "open", "topic": "ship"}
        st.upsert_item(c, item, now=1000.0)
        row = c.execute("SELECT * FROM items WHERE id = 'abc'").fetchone()
        for k, v in item.items():
            assert row[k] == v, k
        assert row["first_seen"] == 1000.0 and row["updated_at"] == 1000.0
    finally:
        c.close()
