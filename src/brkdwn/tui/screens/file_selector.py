from pathlib import Path

from textual import events
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.message import Message
from textual.screen import ModalScreen
from textual.widgets import Button, DirectoryTree
from textual.widgets._directory_tree import DirEntry


class PickerTree(DirectoryTree):
	BINDINGS = [
		Binding("enter", "pick", "IMPORT"),
		Binding("escape", "app.pop_screen", "BACK"),
	]

	class PathPicked(Message):
		def __init__(self, path: Path) -> None:
			super().__init__()
			self.path = path

	def _populate_node(self, node, content) -> None:
		super()._populate_node(node, content)
		if node.data is None:
			return
		parent = node.data.path.parent
		if parent == node.data.path:
			return
		parent_entry = DirEntry(parent)
		parent_entry.is_parent = True
		node.add("..", data=parent_entry, before=0, allow_expand=True)

	def go_to_parent(self, node=None) -> bool:
		"""Navigate to the parent represented by a highlighted '..' entry."""
		node = node or self.cursor_node
		if node is None or node.data is None or not getattr(node.data, "is_parent", False):
			return False
		self.path = node.data.path
		return True

	def action_pick(self) -> None:
		node = self.cursor_node
		if node is None or node.data is None:
			return
		if self.go_to_parent(node):
			return
		if node.data.path.is_dir():
			node.toggle()
		else:
			self.post_message(self.PathPicked(node.data.path))


class DirectoryPickerTree(PickerTree):
	def __init__(self, path: Path, *, initial_selection: Path | None = None, **kwargs) -> None:
		self.initial_selection = initial_selection
		super().__init__(path, **kwargs)
		self.show_root = False

	async def watch_path(self) -> None:
		await super().watch_path()
		if self.initial_selection is None:
			return

		selected_path = self.initial_selection
		self.initial_selection = None
		parent_path = selected_path.parent
		parent_node = self.root
		if parent_path != self.path:
			parent_node = next(
				(
					node
					for node in self.root.children
					if node.data is not None and node.data.path == parent_path
				),
				None,
			)
			if parent_node is None:
				return
			await self.reload_node(parent_node)
			parent_node.expand()

		for node in parent_node.children:
			if node.data is not None and node.data.path == selected_path:
				_ = self._tree_lines
				self.move_cursor(node, animate=False)
				self.focus()
				return

	def filter_paths(self, paths):
		return [path for path in paths if self._safe_is_dir(path)]


class FileSelector(ModalScreen[Path | None]):
	BINDINGS = [
		Binding("escape", "cancel", "CANCEL"),
		Binding("q", "app.quit", "QUIT"),
	]

	def compose(self) -> ComposeResult:
		yield Vertical(
			Vertical(
				PickerTree(Path.home(), id="tree"),
				Button("CONFIRM", classes="dialog-button", id="confirm"),
			),
			classes="dialog",
		)

	def on_mount(self) -> None:
		self.query_one("#tree", PickerTree).show_root = False
		self.notify("Choose your statement from Swedbank, LHV or Revolut")

	def get_highlighted_path(self) -> Path | None:
		"""Return the file under the tree cursor, if one is selected."""
		node = self.query_one("#tree", PickerTree).cursor_node
		if node is None or node.data is None:
			return None
		path = node.data.path
		return path if path.is_file() else None

	def confirm_selection(self) -> None:
		path = self.get_highlighted_path()
		if path is None:
			self.notify("Highlight a file first", severity="warning")
			return
		self.dismiss(path)

	def on_picker_tree_path_picked(self, event: PickerTree.PathPicked) -> None:
		self.dismiss(event.path)

	def on_button_pressed(self, event: Button.Pressed) -> None:
		if event.button.id == "confirm":
			self.confirm_selection()

	def on_click(self, event: events.Click) -> None:
		if event.chain != 2:
			return
		tree = self.query_one("#tree", PickerTree)
		if event.widget is None or tree not in event.widget.ancestors_with_self:
			return
		if tree.go_to_parent():
			return
		if self.get_highlighted_path() is not None:
			self.confirm_selection()

	def action_cancel(self) -> None:
		self.dismiss(None)


class DirectorySelector(ModalScreen[Path | None]):
	"""Choose an export directory, initially focused on the Downloads folder."""

	BINDINGS = [
		Binding("escape", "cancel", "CANCEL"),
		Binding("q", "app.quit", "QUIT"),
	]

	def __init__(self, start_path: Path) -> None:
		super().__init__()
		self.selected_path = start_path if start_path.is_dir() else Path.home()
		self.start_path = self.selected_path.parent.parent

	def compose(self) -> ComposeResult:
		yield Vertical(
			Vertical(
				DirectoryPickerTree(
					self.start_path,
					initial_selection=self.selected_path,
					id="directory-tree",
				),
				Button("SELECT FOLDER", classes="dialog-button", id="confirm-directory"),
			),
			classes="dialog",
		)

	def selected_directory(self) -> Path | None:
		node = self.query_one("#directory-tree", DirectoryPickerTree).cursor_node
		if node is None or node.data is None:
			return None
		path = node.data.path
		return path if path.is_dir() else None

	def on_button_pressed(self, event: Button.Pressed) -> None:
		if event.button.id != "confirm-directory":
			return
		directory = self.selected_directory()
		if directory is None:
			self.notify("Highlight a folder first", severity="warning")
			return
		self.dismiss(directory)

	def on_click(self, event: events.Click) -> None:
		if event.chain != 2 or event.widget is None:
			return
		tree = self.query_one("#directory-tree", DirectoryPickerTree)
		if tree not in event.widget.ancestors_with_self:
			return
		if tree.go_to_parent():
			return
		directory = self.selected_directory()
		if directory is not None:
			self.dismiss(directory)

	def action_cancel(self) -> None:
		self.dismiss(None)
