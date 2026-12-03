from textual.binding import Binding
import csv
from pathlib import Path
from brkdwn.parsers.lhv_parser import csv_to_dict_lhv
from brkdwn.parsers.swedbank_parser import csv_to_dict_swedbank
from brkdwn.parsers.revolut_parser import csv_to_dict_revolut
from brkdwn.db import find_matching_import, insert_from_parser_to_db

from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Static, Button, Footer
from textual.containers import Vertical, Horizontal
from brkdwn.tui.screens.file_selector import FileSelector
from brkdwn.tui.screens.transactions import Transactions


LOGO = r"""
╔══════════════════════════════════════════════════════╗
║ ██████╗ ██████╗ ██╗  ██╗██████╗ ██╗    ██╗███╗   ██╗ ║
║ ██╔══██╗██╔══██╗██║ ██╔╝██╔══██╗██║    ██║████╗  ██║ ║
║ ██████╔╝██████╔╝█████╔╝ ██║  ██║██║ █╗ ██║██╔██╗ ██║ ║
║ ██╔══██╗██╔══██╗██╔═██╗ ██║  ██║██║███╗██║██║╚██╗██║ ║
║ ██████╔╝██║  ██║██║  ██╗██████╔╝╚███╔███╔╝██║ ╚████║ ║
║ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝  ╚══╝╚══╝ ╚═╝  ╚═══╝ ║
╚══════════════════════════════════════════════════════╝
"""

class ImportScreen(Screen):
	def compose(self) -> ComposeResult:
		yield Vertical(
			Vertical(
				Static(LOGO, id="logo", markup=False),
				Horizontal(
					Button("IMPORT", classes="button", id="import"),
				),
				classes="center",
			),
			id="layout",
		)
		yield Footer(show_command_palette=False)

	def on_button_pressed(self, event: Button.Pressed) -> None:
		if event.button.id == "import":
			#self.app.clear_notifications()
			self.app.push_screen(FileSelector(), self.on_file_chosen) # push file selector on top

	def on_file_chosen(self, path: Path | None) -> None:
		"""Get path and use parser to import to db"""
		PARSERS = (csv_to_dict_lhv, csv_to_dict_swedbank, csv_to_dict_revolut) # declare parsers

		if path is None:
			return
		if path.suffix.lower() != ".csv": # check if file extension is csv
			self.notify("Please select a .csv file to import", severity="warning")
			return
		
		self.notify(f"Importing {path.name}")

		try:
			for parse in PARSERS:
				data = parse(path)
				if data is None:
					continue

				existing_import = find_matching_import(data)
				if existing_import is not None:
					self.notify(
						f"{path.name} was already imported as {existing_import['filename']}",
						severity="warning",
					)
					return

				if insert_from_parser_to_db(data, path.name) is None:
					self.notify(f"{path.name} was already imported", severity="warning")
					return

				self.notify(f"Imported {path.name}")
				self.app.switch_screen(Transactions())
				return
		except (OSError, UnicodeError, csv.Error, ValueError) as error:
			self.notify(f"Could not import {path.name}: {error}", severity="error")
			return
		# every parser failed on this point (probably unsupported bank)
		self.notify("Please select a valid statement from Swedbank, LHV or Revolut", severity="warning")
