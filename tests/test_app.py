import json
import re
from pathlib import Path

import pytest

import db
from utils import telefon_gecerli_mi

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = (ROOT / "database" / "schema.sql").read_text(encoding="utf-8")
CODE = "\n".join(p.read_text(encoding="utf-8") for p in ROOT.glob("*.py"))


def params(text):
    return set(re.findall(r"@(\w+)", text))


def test_every_procedure_call_matches_the_schema():
    calls = re.findall(r'EXEC (sp_\w+)([^"]*)"', CODE)
    assert len({name for name, _ in calls}) == 11
    for name, arguments in calls:
        header = re.search(rf"CREATE PROCEDURE {name}\b(.*?)\nAS\n", SCHEMA, re.S)
        assert header, f"{name} is not in schema.sql"
        assert params(arguments) == params(header.group(1)), name


def test_every_view_and_table_exists():
    used = set(re.findall(r"(?:FROM|JOIN|INTO|UPDATE)\s+(vw_\w+|[A-Z][a-z]\w+)", CODE))
    created = set(re.findall(r"CREATE (?:TABLE|VIEW) (\w+)", SCHEMA))
    assert len(used) >= 10
    assert used <= created


@pytest.mark.parametrize("telefon, gecerli", [
    ("05551234567", True), ("0555123456", False), ("15551234567", False), ("0555 123 456", False),
])
def test_phone(telefon, gecerli):
    assert telefon_gecerli_mi(telefon) is gecerli


def test_config_file_and_environment(tmp_path, monkeypatch):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"username": "app", "password": "dosya"}), encoding="utf-8")
    monkeypatch.setattr(db, "CONFIG_PATH", path)
    for name in db.ORTAM.values():
        monkeypatch.delenv(name, raising=False)
    assert db.ayarlari_oku()["password"] == "dosya"
    monkeypatch.setenv("DB_PASSWORD", "ortam")
    assert db.ayarlari_oku()["password"] == "ortam"


def test_missing_password_gives_clear_error(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "CONFIG_PATH", tmp_path / "yok.json")
    for name in db.ORTAM.values():
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(RuntimeError, match="config.example.json"):
        db.ayarlari_oku()


def test_special_characters_in_password():
    text = db.baglanti_metni({"server": "s", "database": "d", "username": "u", "password": "a;b}c"})
    assert "PWD={a;b}}c};" in text
