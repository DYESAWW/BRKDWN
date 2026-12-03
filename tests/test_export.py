import csv

from brkdwn import db
from brkdwn.export import export_db_to_csv


def test_export_writes_database_transactions_to_the_requested_path(tmp_path, monkeypatch):
	monkeypatch.setattr(db, "DB_PATH", tmp_path / "brkdwn.db")
	db.init_db()
	db.insert_from_parser_to_db(
		{
			"IBAN": ["EE123"],
			"date": ["20260101"],
			"description": ["Salary"],
			"currency": ["EUR"],
			"amount": [100.0],
		},
		"statement.csv",
	)
	output_path = tmp_path / "transactions.csv"

	export_db_to_csv(output_path)

	with output_path.open(newline="", encoding="utf-8") as exported:
		assert list(csv.reader(exported)) == [
			["IBAN", "Date", "Description", "Currency", "Amount"],
			["EE123", "20260101", "Salary", "EUR", "100.0"],
		]
