from contextlib import closing

from brkdwn import db


def test_import_history_detects_duplicate_contents_and_deletes_its_range(tmp_path, monkeypatch):
	monkeypatch.setattr(db, "DB_PATH", tmp_path / "brkdwn.db")
	db.init_db()
	statement = {
		"IBAN": ["EE123", "EE123"],
		"date": ["20260101", "20260102"],
		"description": ["Salary", "Rent"],
		"currency": ["EUR", "EUR"],
		"amount": [1000.0, -500.0],
	}

	import_id = db.insert_from_parser_to_db(statement, "january.csv")

	assert import_id is not None
	history = db.list_imports()
	assert len(history) == 1
	assert history[0]["iban"] == "EE123"
	assert history[0]["filename"] == "january.csv"
	assert history[0]["first_transaction_id"] == 1
	assert history[0]["last_transaction_id"] == 2
	assert history[0]["transaction_count"] == 2
	assert db.find_matching_import(statement)["id"] == import_id
	assert db.insert_from_parser_to_db(statement, "renamed-copy.csv") is None

	with closing(db.get_connection()) as connection:
		count = connection.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
	assert count == 2

	assert db.delete_import(import_id)
	assert db.list_imports() == []
	with closing(db.get_connection()) as connection:
		count = connection.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
	assert count == 0
