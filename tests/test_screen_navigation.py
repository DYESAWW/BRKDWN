from brkdwn import db
from brkdwn.tui.app import BrkdwnApp
from brkdwn.tui.screens.export_screen import ExportScreen
from brkdwn.tui.screens.import_history import ImportHistory
from brkdwn.tui.screens.import_screen import ImportScreen
from brkdwn.tui.screens.transactions import Transactions
from textual.widgets import DataTable


async def test_top_level_navigation_switches_screens_without_reload_error(tmp_path, monkeypatch):
	monkeypatch.setattr(db, "DB_PATH", tmp_path / "brkdwn.db")
	db.init_db()
	app = BrkdwnApp()

	async with app.run_test() as pilot:
		await pilot.pause()
		assert isinstance(app.screen, ImportScreen)

		await pilot.press("t")
		await pilot.pause()
		assert isinstance(app.screen, Transactions)

		await pilot.press("h")
		await pilot.pause()
		assert isinstance(app.screen, ImportHistory)


async def test_copy_binding_and_export_overlay(tmp_path, monkeypatch):
	monkeypatch.setattr(db, "DB_PATH", tmp_path / "brkdwn.db")
	db.init_db()
	db.insert_from_parser_to_db(
		{
			"IBAN": ["EE123"],
			"date": ["20260101"],
			"description": ["Test"],
			"currency": ["EUR"],
			"amount": [1.0],
		},
		"statement.csv",
	)
	app = BrkdwnApp()

	async with app.run_test() as pilot:
		await pilot.pause()
		assert isinstance(app.screen, Transactions)
		app.screen.query_one(DataTable).focus()
		await pilot.press("enter")
		assert app.clipboard == "EE123"

		await pilot.press("e")
		await pilot.pause()
		assert isinstance(app.screen, ExportScreen)
