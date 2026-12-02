import pytest
from main import WatchlistDB


# Each test gets a FRESH temporary database (isolated from your real one)
@pytest.fixture
def db(tmp_path):
    return WatchlistDB(db_name=str(tmp_path / "test.db"))


# Adding a symbol puts it in the watchlist
def test_add_and_get_watchlist(db):
    db.add_symbol("bitcoin")
    symbols = [coin["symbol"] for coin in db.get_watchlist()]
    assert "bitcoin" in symbols


# Adding the same symbol twice doesn't create a duplicate
def test_no_duplicate_symbols(db):
    db.add_symbol("bitcoin")
    db.add_symbol("bitcoin")
    symbols = [coin["symbol"] for coin in db.get_watchlist()]
    assert symbols.count("bitcoin") == 1


# Saving a price then reading history returns it
def test_save_and_get_price_history(db):
    db.save_price("bitcoin", 50000)
    history = db.get_price_history("bitcoin")
    assert len(history) == 1
    assert history[0]["price"] == 50000


# A just-saved price is "fresh", so the cache returns it
def test_recent_price_returns_fresh(db):
    db.save_price("bitcoin", 50000)
    assert db.get_recent_price("bitcoin") == 50000


# No saved price → cache returns None (meaning "go fetch")
def test_recent_price_none_when_empty(db):
    assert db.get_recent_price("ethereum") is None