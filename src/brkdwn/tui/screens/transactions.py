from rich.text import Text
from textual import events
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import DataTable, Footer, Sparkline

from brkdwn.db import fetch_from_db_to_table


class CopyableDataTable(DataTable):
	async def _on_click(self, event: events.Click) -> None:
		await super()._on_click(event)
		if event.chain == 2 and self.row_count:
			self.screen.action_copy_cell()


class Transactions(Screen):
	BINDINGS = [
		Binding("enter", "copy_cell", "COPY", show=True, priority=True),
	]

	def compose(self) -> ComposeResult:
		yield Vertical(
			CopyableDataTable(zebra_stripes=True, id="transactions-table"),
			Sparkline([]),
		)
		yield Footer(classes="prevent_footer_overlap", show_command_palette=False)

	def on_screen_resume(self) -> None:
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
		sparkline = self.query_one(Sparkline)
		sparkline.data = [row[4] for row in rows[1:]] # no clear needed. this line substitutes old data if presented

	def action_copy_cell(self) -> None:
		"""Copy the selected cell through both terminal and desktop clipboard paths."""
		table = self.query_one(DataTable)
		if not table.has_focus or table.row_count == 0:
			return

		cell = table.get_cell_at(table.cursor_coordinate)
		cell_content = cell.plain if isinstance(cell, Text) else str(cell)
		self.app.copy_to_clipboard(cell_content)
		self.notify("Copied selected cell to clipboard", timeout=2)
