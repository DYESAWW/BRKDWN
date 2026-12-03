from textual.app import App
from textual.binding import Binding
from textual.theme import Theme

from brkdwn.db import is_empty_db
from brkdwn.tui.screens.about_screen import AboutScreen
from brkdwn.tui.screens.export_screen import ExportScreen
from brkdwn.tui.screens.import_history import ImportHistory
from brkdwn.tui.screens.import_screen import ImportScreen
from brkdwn.tui.screens.transactions import Transactions


BRKDWN_THEME = Theme(
	name="BRKDWN",
	primary="#e5c890",
	accent="#e64553",
	foreground="#cad3f5",
	background="#1e2030",
	surface="#1e2030",
	panel="#24273a",
	dark=True,
)


class BrkdwnApp(App):
	CSS_PATH = "app.tcss"
	BINDINGS = [
		Binding("q", "app.quit", "QUIT"),
		Binding("h", "push_about_screen", "HELP"),
		Binding("e", "push_export_screen", "EXPORT"),
		Binding("H", "push_history_screen", "HISTORY"),
		Binding("i", "import_switch", "IMPORT"),
		Binding("t", "transactions_switch", "TRANSACTIONS"),
	]

	def on_mount(self) -> None:
		self.register_theme(BRKDWN_THEME)
		self.theme = "BRKDWN"
		if is_empty_db():
			self.push_screen(ImportScreen())
		else:
			self.push_screen(Transactions())

	def push_screen(self, screen, callback=None, wait_for_dismiss=False):
		self.clear_notifications()
		return super().push_screen(screen, callback, wait_for_dismiss=wait_for_dismiss)

	def pop_screen(self):
		self.clear_notifications()
		return super().pop_screen()

	def action_push_about_screen(self) -> None:
		self.push_screen(AboutScreen())

	def action_push_export_screen(self) -> None:
		self.push_screen(ExportScreen())

	def action_push_history_screen(self) -> None:
		self.push_screen(ImportHistory())

	def action_import_switch(self) -> None:
		if not isinstance(self.screen, ImportScreen):
			self.switch_screen(ImportScreen())

	def action_transactions_switch(self) -> None:
		if not isinstance(self.screen, Transactions):
			self.switch_screen(Transactions())
