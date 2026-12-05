from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Footer, Static


class AboutScreen(ModalScreen[None]):
	BINDINGS = [
		Binding("escape", "dismiss", "BACK"),
		Binding("q", "app.quit", "QUIT"),
	]

	def compose(self) -> ComposeResult:
		yield VerticalScroll(
			Static("BRKDWN", id="about-title"),
			Vertical(
				Static("ABOUT THE PROJECT", classes="about-heading"),
				Static("BRKDWN helps users manage their income and expenses in one place."),
				classes="about-box",
			),
			Vertical(
				Static("HOW IT WORKS", classes="about-heading"),
				Static("1. Import bank statements as CSV files."),
				Static("2. Combine statements from different banks."),
				Static("3. View your income and expenses."),
				Static("4. Export combined statements as a CSV file."),
				classes="about-box",
			),
			Vertical(
				Static("SUPPORTED BANKS", classes="about-heading"),
				Static("Swedbank | LHV | Revolut"),
				classes="about-box",
			),
			Vertical(
				Static("DEVELOPMENT ENVIRONMENT", classes="about-heading"),
				Static("Programming language: Python"),
				Static("User interface: Textual"),
				Static("Styling: TCSS"),
				Static("Database: SQLite3"),
				Static("Testing: pytest"),
				classes="about-box",
			),
			Vertical(
				Static("DEVELOPERS", classes="about-heading"),
				Static("Konstantin Razdolski"),
				Static("Ain August Talts"),
				classes="about-box",
			),
			

            Vertical(
                Static("HELP", classes="about-heading"),
                Static("KEYBOARD SHORTCUTS"),
                Static("q - Quit the application"),
                Static("h - Open help"),
                Static("Shift + H - Open import history"),
                Static("e - Open export screen"),
                Static("i - Open import screen"),
                Static("t - Open transactions screen"),
                Static("Esc - Go back or cancel"),
                Static("Ctrl + Enter - Export transactions"),
                Static("Enter - Select a file for import"),
                Static("Enter - Copy selected table cell"),
                Static("Enter - Confirm deletion"),
                Static("Delete / Backspace - Delete selected import"),
                Static(""),
                Static("MOUSE CONTROLS"),
                Static("Double-click a table cell to copy its text."),
                Static("Double-click a folder in the file selector to select it."),
                classes="about-box",
            ),
            classes="dialog about-dialog",
            id="about-content",
		)

	def action_dismiss(self) -> None:
		self.dismiss(None)
