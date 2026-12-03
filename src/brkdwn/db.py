"""SQLite persistence for BRKDWN."""

import sqlite3
from contextlib import closing
from datetime import datetime
from typing import Any

from platformdirs import user_data_path


APP_NAME = "BRKDWN"
DB_PATH = user_data_path(APP_NAME, appauthor=False) / "database.db"
TRANSACTION_FIELDS = ("IBAN", "date", "description", "currency", "amount")


def get_connection() -> sqlite3.Connection:
	"""Return a connection to the per-user BRKDWN database."""
	DB_PATH.parent.mkdir(parents=True, exist_ok=True)
	connection = sqlite3.connect(DB_PATH)
	connection.row_factory = sqlite3.Row
	return connection


def init_db() -> None:
	"""Create the database schema if it does not already exist."""
	with closing(get_connection()) as connection:
		with connection:
			connection.execute(
				"""
				CREATE TABLE IF NOT EXISTS transactions (
					id INTEGER PRIMARY KEY AUTOINCREMENT,
					IBAN TEXT NOT NULL,
					date TEXT NOT NULL,
					description TEXT,
					currency TEXT NOT NULL,
					amount REAL NOT NULL
				)
				"""
			)
			connection.execute(
				"""
				CREATE TABLE IF NOT EXISTS imports (
					id INTEGER PRIMARY KEY AUTOINCREMENT,
					iban TEXT NOT NULL,
					filename TEXT NOT NULL,
					imported_at TEXT NOT NULL,
					first_transaction_id INTEGER NOT NULL,
					last_transaction_id INTEGER NOT NULL,
					transaction_count INTEGER NOT NULL CHECK (transaction_count > 0),
					FOREIGN KEY (first_transaction_id) REFERENCES transactions(id),
					FOREIGN KEY (last_transaction_id) REFERENCES transactions(id)
				)
				"""
			)


def _transaction_rows(data: dict[str, list[Any]]) -> list[tuple[str, str, str, str, float]]:
	"""Validate parser output and convert it into comparable database rows."""
	try:
		lengths = {len(data[field]) for field in TRANSACTION_FIELDS}
	except (KeyError, TypeError) as error:
		raise ValueError("Parser returned an incomplete transaction record") from error

	if len(lengths) != 1:
		raise ValueError("Parser returned transaction columns of different lengths")
	if not lengths or lengths == {0}:
		raise ValueError("The statement contains no transactions")

	return [
		(
			str(data["IBAN"][index]),
			str(data["date"][index]),
			str(data["description"][index]),
			str(data["currency"][index]),
			float(data["amount"][index]),
		)
		for index in range(lengths.pop())
	]


def _find_matching_import(
	connection: sqlite3.Connection, transaction_rows: list[tuple[str, str, str, str, float]]
) -> sqlite3.Row | None:
	"""Find an import whose persisted transaction range exactly matches rows."""
	imports = connection.execute(
		"""
		SELECT id, iban, filename, imported_at, first_transaction_id,
			   last_transaction_id, transaction_count
		FROM imports
		ORDER BY id
		"""
	).fetchall()

	for imported in imports:
		if imported["transaction_count"] != len(transaction_rows):
			continue
		stored_rows = connection.execute(
			"""
			SELECT IBAN, date, description, currency, amount
			FROM transactions
			WHERE id BETWEEN ? AND ?
			ORDER BY id
			""",
			(imported["first_transaction_id"], imported["last_transaction_id"]),
		).fetchall()
		stored_values = [
			(
				row["IBAN"],
				row["date"],
				row["description"],
				row["currency"],
				float(row["amount"]),
			)
			for row in stored_rows
		]
		if stored_values == transaction_rows:
			return imported
	return None


def find_matching_import(data: dict[str, list[Any]]) -> sqlite3.Row | None:
	"""Return the existing import with the same actual transaction contents."""
	transaction_rows = _transaction_rows(data)
	with closing(get_connection()) as connection:
		return _find_matching_import(connection, transaction_rows)


def insert_from_parser_to_db(data: dict[str, list[Any]], filename: str) -> int | None:
	"""Persist a statement and its import-history range.

	Returns the import id, or ``None`` if an identical import already exists.
	"""
	transaction_rows = _transaction_rows(data)
	with closing(get_connection()) as connection:
		with connection:
			if _find_matching_import(connection, transaction_rows) is not None:
				return None

			first_transaction_id: int | None = None
			last_transaction_id: int | None = None
			for transaction in transaction_rows:
				cursor = connection.execute(
					"""
					INSERT INTO transactions (IBAN, date, description, currency, amount)
					VALUES (?, ?, ?, ?, ?)
					""",
					transaction,
				)
				if first_transaction_id is None:
					first_transaction_id = cursor.lastrowid
				last_transaction_id = cursor.lastrowid

			ibans = ", ".join(sorted({row[0] for row in transaction_rows}))
			cursor = connection.execute(
				"""
				INSERT INTO imports (
					iban, filename, imported_at, first_transaction_id,
					last_transaction_id, transaction_count
				) VALUES (?, ?, ?, ?, ?, ?)
				""",
				(
					ibans,
					filename,
					datetime.now().astimezone().isoformat(),
					first_transaction_id,
					last_transaction_id,
					len(transaction_rows),
				),
			)
			return cursor.lastrowid


def list_imports() -> list[sqlite3.Row]:
	"""Return import history with its saved transaction-id ranges."""
	with closing(get_connection()) as connection:
		return connection.execute(
			"""
			SELECT id, iban, filename, imported_at, first_transaction_id,
				   last_transaction_id, transaction_count
			FROM imports
			ORDER BY imported_at DESC, id DESC
			"""
		).fetchall()


def delete_import(import_id: int) -> bool:
	"""Delete an import-history entry and exactly the transactions in its range."""
	with closing(get_connection()) as connection:
		with connection:
			imported = connection.execute(
				"""
				SELECT first_transaction_id, last_transaction_id
				FROM imports
				WHERE id = ?
				""",
				(import_id,),
			).fetchone()
			if imported is None:
				return False
			connection.execute(
				"DELETE FROM transactions WHERE id BETWEEN ? AND ?",
				(imported["first_transaction_id"], imported["last_transaction_id"]),
			)
			connection.execute("DELETE FROM imports WHERE id = ?", (import_id,))
			return True


def sum_incomes() -> float:
	"""Sum positive transaction amounts."""
	with closing(get_connection()) as connection:
		result = connection.execute(
			"SELECT COALESCE(SUM(amount), 0) AS total FROM transactions WHERE amount > 0"
		).fetchone()
	return float(result["total"])


def sum_costs() -> float:
	"""Sum negative transaction amounts."""
	with closing(get_connection()) as connection:
		result = connection.execute(
			"SELECT COALESCE(SUM(amount), 0) AS total FROM transactions WHERE amount < 0"
		).fetchone()
	return float(result["total"])


def is_empty_db() -> bool:
	"""Return whether the transaction table contains no rows."""
	with closing(get_connection()) as connection:
		result = connection.execute("SELECT EXISTS(SELECT 1 FROM transactions)").fetchone()
	return not bool(result[0])


def fetch_from_db_to_table() -> list[tuple[Any, ...]]:
	"""Return formatted transactions, newest date first, for the table UI."""
	with closing(get_connection()) as connection:
		rows = connection.execute(
			"""
			SELECT IBAN, date, description, currency, amount
			FROM transactions
			ORDER BY date DESC, id DESC
			"""
		).fetchall()

	output_rows: list[tuple[Any, ...]] = [
		("IBAN", "DATE", "DESCRIPTION", "CURRENCY", "AMOUNT")
	]
	for row in rows:
		try:
			formatted_date = datetime.strptime(row["date"], "%Y%m%d").strftime("%d %b %Y")
		except ValueError:
			formatted_date = row["date"]
		output_rows.append(
			(
				row["IBAN"],
				formatted_date,
				row["description"],
				row["currency"],
				row["amount"],
			)
		)
	return output_rows
