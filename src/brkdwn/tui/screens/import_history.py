from datetime import datetime

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import DataTable, Footer, Static

from brkdwn.db import delete_import, list_imports


def relative_import_time(timestamp: str) -> str:
	"""Format an ISO timestamp for a compact import-history table."""
	imported_at = datetime.fromisoformat(timestamp)
	now = datetime.now(imported_at.tzinfo) if imported_at.tzinfo else datetime.now()
	seconds = max(0, int((now - imported_at).total_seconds()))
	if seconds < 60:
		return f"{seconds} second{'s' if seconds != 1 else ''} ago"
	if seconds < 3600:
		minutes = seconds // 60
		return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
	if seconds < 86400:
		hours = seconds // 3600
		return f"{hours} hour{'s' if hours != 1 else ''} ago"
	if seconds < 604800:
		days = seconds // 86400
		return f"{days} day{'s' if days != 1 else ''} ago"
	return f"{imported_at.strftime('%d %b %Y, %H:%M')} ({seconds // 604800} weeks ago)"


class DeleteImportConfirmation(ModalScreen[bool]):
	"""Require confirmation before removing an import and its transactions."""

	BINDINGS = [
		Binding("escape", "cancel", "CANCEL"),
		Binding("enter", "confirm", "DELETE"),
	]

	def compose(self) -> ComposeResult:
		yield Vertical(
			Vertical(
				Static("Delete this import and all transactions it added?", markup=False),
				Static("ENTER to delete · ESC to cancel", classes="dialog-hint"),
				classes="dialog confirmation-dialog",
			),
			classes="overlay",
		)

	def action_cancel(self) -> None:
		self.dismiss(False)

	def action_confirm(self) -> None:
		self.dismiss(True)


class ImportHistory(ModalScreen[None]):
	"""Display persisted imports and allow deleting a selected import."""

	BINDINGS = [
		Binding("delete", "delete_selected", "DELETE SELECTED"),
		Binding("backspace", "delete_selected", "DELETE SELECTED"),
		Binding("escape", "dismiss", "BACK"),
	]

	def __init__(self) -> None:
		super().__init__()
		self._imports = []

	def compose(self) -> ComposeResult:
		yield Vertical(
			Static("IMPORT HISTORY", classes="overlay-title"),
			DataTable(zebra_stripes=True, id="import-history-table"),
			Static("press DEL or BACKSPACE to revert selected import"),
			classes="dialog history-dialog",
		)

	def on_mount(self) -> None:
		table = self.query_one(DataTable)
		table.add_columns("IBAN", "FILE", "IMPORTED", "TRANSACTIONS")
		self.reload_history()

	def reload_history(self) -> None:
		table = self.query_one(DataTable)
		table.clear()
		self._imports = list_imports()
		for imported in self._imports:
			table.add_row(
				imported["iban"],
				imported["filename"],
				relative_import_time(imported["imported_at"]),
				str(imported["transaction_count"]),
			)

	def action_delete_selected(self) -> None:
		table = self.query_one(DataTable)
		if not self._imports:
			self.notify("There are no imports to delete", severity="warning")
			return
		import_id = self._imports[table.cursor_row]["id"]
		self.app.push_screen(
			DeleteImportConfirmation(),
			lambda confirmed: self._delete_import(import_id, confirmed),
		)

	def _delete_import(self, import_id: int, confirmed: bool | None) -> None:
		if not confirmed:
			return
		if delete_import(import_id):
			self.reload_history()
			self.notify("Import and its transactions deleted")
		else:
			self.notify("That import no longer exists", severity="warning")

	def action_dismiss(self) -> None:
		self.dismiss(None)
