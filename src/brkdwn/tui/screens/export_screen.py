from pathlib import Path

from platformdirs import user_downloads_path
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Footer, Input, Static

from brkdwn.export import export_db_to_csv
from brkdwn.tui.screens.file_selector import DirectorySelector


class ExportScreen(ModalScreen[None]):
	"""Collect a filename and directory before exporting transactions to CSV."""

	BINDINGS = [
		Binding("escape", "dismiss", "CANCEL"),
		Binding("ctrl+enter", "export", "EXPORT"),
	]

	def __init__(self) -> None:
		super().__init__()
		self.export_directory = user_downloads_path()

	def compose(self) -> ComposeResult:
		yield Vertical(
			Static("EXPORT CSV", classes="overlay-title"),
			Static("FILENAME", classes="field-label"),
			Input(value="brkdwn-export.csv", id="export-filename"),
			Static("LOCATION", classes="field-label"),
			Static(str(self.export_directory), id="export-location", markup=False),
			Horizontal(
				Button("CHOOSE FOLDER", classes="dialog-button", id="choose-folder"),
				Button("EXPORT", classes="dialog-button", id="export"),
				classes="dialog-buttons",
			),
			classes="dialog export-dialog",
		)
		yield Footer(classes="prevent_footer_overlap", show_command_palette=False)

	def on_button_pressed(self, event: Button.Pressed) -> None:
		if event.button.id == "choose-folder":
			self.app.push_screen(
				DirectorySelector(self.export_directory),
				self._set_export_directory,
			)
		elif event.button.id == "export":
			self.action_export()

	def _set_export_directory(self, directory: Path | None) -> None:
		if directory is None:
			return
		self.export_directory = directory
		self.query_one("#export-location", Static).update(str(directory))

	def action_export(self) -> None:
		filename = self.query_one("#export-filename", Input).value.strip()
		if not filename or Path(filename).name != filename:
			self.notify("Enter a filename without a path", severity="warning")
			return
		if not filename.lower().endswith(".csv"):
			filename = f"{filename}.csv"

		output_path = self.export_directory / filename
		if output_path.exists():
			self.notify(f"{output_path.name} already exists; choose another filename", severity="warning")
			return
		try:
			export_db_to_csv(output_path)
		except OSError as error:
			self.notify(f"Could not export CSV: {error}", severity="error")
			return
		self.notify(f"Exported {output_path.name}")

	def action_dismiss(self) -> None:
		self.dismiss(None)
