import pytest

from linkly import app, config
from linkly.core.shortener import InvalidURL, NotFound
from linkly.storage import db


@pytest.fixture
def service(tmp_path, monkeypatch):
    monkeypatch.setenv("LINKLY_DB", str(tmp_path / "t.db"))
    settings = config.load()
    db.migrate(settings.db_path)
    return app.build(settings)[1]


def test_roundtrip(service):
    link = service.shorten("https://example.com/x")
    assert service.resolve(link.code) == "https://example.com/x"


def test_rejects_non_http(service):
    with pytest.raises(InvalidURL):
        service.shorten("ftp://example.com")


def test_unknown_code(service):
    with pytest.raises(NotFound):
        service.resolve("zzzz")
