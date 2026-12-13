from rich.text import Text
from textual import events
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import DataTable, Footer, Sparkline, Label

from brkdwn.db import fetch_from_db_to_table, sum_costs, sum_incomes


class CopyableDataTable(DataTable):
	async def _on_click(self, event: events.Click) -> None:
		await super()._on_click(event)
		if event.chain == 2 and self.row_count:
			self.screen.action_copy_cell()

class StatusFooter(Footer):
	DEFAULT_CSS = """
	StatusFooter Label.footer-status {
		dock: right;
		padding: 0 1;
	}
	"""

	status = "Ready"

	def compose(self) -> ComposeResult:
		yield from super().compose()
		yield Label(self.status, classes="footer-status")

	def set_status(self, text: str) -> None:
		self.status = text
		for label in self.query(".footer-status"):
			label.update(text)


class Transactions(Screen):
	BINDINGS = [
		Binding("enter", "copy_cell", "COPY", show=True, priority=True),
	]

	def compose(self) -> ComposeResult:
		yield Vertical(
			CopyableDataTable(zebra_stripes=True, id="transactions-table"),
			Sparkline([]),
		)
		yield StatusFooter(classes="prevent_footer_overlap", show_command_palette=False)

	def on_screen_resume(self) -> None:
		# table update
		rows = fetch_from_db_to_table()
		table = self.query_one(DataTable)
		table.clear(columns=True)
		table.add_columns(*[Text(str(column), style="#e5c890", justify="left") for column in rows[0]])
		for row in rows[1:]:
			styled_row = []
			for cell in row:
				if isinstance(cell, (int, float)) and cell > 0:
					styled_row.append(Text(str(cell), style="#a6da95", justify="center"))
				elif isinstance(cell, (int, float)) and cell < 0:
					styled_row.append(Text(str(cell), style="#e64553", justify="center"))
				elif isinstance(cell, (int, float)):
					styled_row.append(Text(str(cell), justify="center"))
				else:
					styled_row.append(Text(str(cell), justify="left"))
			table.add_row(*styled_row)
		
		# sparkline update
		sparkline = self.query_one(Sparkline)
		sparkline.data = [row[4] for row in rows[1:]] # no clear needed. this line substitutes old data if presented

		# footer labels' update
		transactions_amount_text = Text(f"{len(rows) - 1} transactions", style="#e5c890")
		balance = round(sum_incomes() + sum_costs(), 2)
		if balance > 0:
			balance_text = Text(f"balance: {balance}", style="#a6da95")
		elif balance < 0:
			balance_text = Text(f"balance: {balance}", style="#e64553")
		else:
			balance_text = Text(f"balance: {balance}", style="#e5c890")
		self.query_one(StatusFooter).set_status(transactions_amount_text + Text(" | ", style="#cad3f5") + balance_text)

	def action_copy_cell(self) -> None:
		"""Copy the selected cell through both terminal and desktop clipboard paths."""
		table = self.query_one(DataTable)
		if not table.has_focus or table.row_count == 0:
			return

		cell = table.get_cell_at(table.cursor_coordinate)
		cell_content = cell.plain if isinstance(cell, Text) else str(cell)
		self.app.copy_to_clipboard(cell_content)
		self.notify("Copied selected cell to clipboard", timeout=2)