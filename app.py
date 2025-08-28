import sys
import json
import subprocess
import os
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QListWidget,
    QLabel, QFormLayout, QPushButton, QFileDialog, QSpinBox, QTextEdit,
    QMessageBox, QCheckBox, QSplitter, QDoubleSpinBox, QDialog, QTextBrowser,
    QScrollArea
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QDragEnterEvent, QDropEvent, QFont, QFontDatabase, QPixmap
import markdown


class WorkerThread(QThread):
    """Handles background execution of shell commands."""
    output_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(int)

    def __init__(self, command):
        super().__init__()
        self.command = command

    def run(self):
        process = subprocess.Popen(
            self.command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        for line in process.stdout:
            self.output_signal.emit(line.rstrip())
        process.wait()
        self.finished_signal.emit(process.returncode)


class FileDropLineEdit(QLineEdit):
    """Custom QLineEdit to handle file drag-and-drop functionality."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dropEvent(self, event: QDropEvent):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if urls:
                path = urls[0].toLocalFile()
                self.setText(path)
            event.acceptProposedAction()
        else:
            super().dropEvent(event)


class ProjectRunner(QWidget):
    """Main application widget to manage and execute projects."""
    def __init__(self, scripts_root: str):
        super().__init__()
        self.scripts_root = Path(scripts_root)
        self.projects = []
        self.current_config = None
        self.inputs_widgets = {}
        self.worker_thread = None
        self.form_layout = QFormLayout()

        self.setWindowTitle("Script Archive - Project Runner")
        self.setMinimumSize(720, 480)

        self.setup_ui()
        self.load_projects()

    def setup_ui(self):
        """Sets up the user interface for the application."""
        main_layout = QVBoxLayout()

        search_layout = QHBoxLayout()
        search_label = QLabel("Search project:")
        self.search_edit = QLineEdit()
        self.search_edit.textChanged.connect(self.filter_projects)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_edit)

        reload_button = QPushButton("Reload")
        reload_button.clicked.connect(self.reload_scripts)
        search_layout.addWidget(reload_button)

        help_button = QPushButton("?")
        help_button.clicked.connect(self.show_help)
        search_layout.addWidget(help_button)

        project_list_layout = QVBoxLayout()
        project_list_label = QLabel("Available Projects:")
        self.project_list = QListWidget()
        self.project_list.currentTextChanged.connect(self.project_selected)
        project_list_layout.addWidget(project_list_label)
        project_list_layout.addWidget(self.project_list)

        form_layout_container = QVBoxLayout()
        form_label = QLabel("Project Configuration:")
        form_layout_container.addWidget(form_label)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_content.setLayout(self.form_layout)
        scroll_area.setWidget(scroll_content)

        form_layout_container.addWidget(scroll_area)

        run_button_layout = QHBoxLayout()
        self.run_btn = QPushButton("Run")
        self.run_btn.setEnabled(False)
        self.run_btn.clicked.connect(self.run_project)
        run_button_layout.addStretch()
        run_button_layout.addWidget(self.run_btn)

        splitter = QSplitter(Qt.Orientation.Vertical)
        main_widget = QWidget()
        main_widget_layout = QVBoxLayout()
        main_widget_layout.addLayout(search_layout)
        main_widget_layout.addLayout(project_list_layout)
        main_widget_layout.addLayout(form_layout_container)
        main_widget_layout.addLayout(run_button_layout)
        main_widget.setLayout(main_widget_layout)

        output_widget = QWidget()
        output_layout = QVBoxLayout()
        output_label = QLabel("Output Console:")
        self.output_console = QTextEdit()
        self.output_console.setReadOnly(True)
        output_layout.addWidget(output_label)
        output_layout.addWidget(self.output_console)
        output_widget.setLayout(output_layout)

        description_widget = QWidget()
        description_layout = QVBoxLayout()
        description_label = QLabel("Project Description:")
        self.description_viewer = QTextEdit()
        self.description_viewer.setReadOnly(True)
        description_layout.addWidget(description_label)
        description_layout.addWidget(self.description_viewer)
        description_widget.setLayout(description_layout)

        splitter.addWidget(main_widget)
        splitter.addWidget(output_widget)
        splitter.addWidget(description_widget)
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 1)
        splitter.setStretchFactor(2, 1)

        self.setLayout(QVBoxLayout())
        self.layout().addWidget(splitter)

    def load_projects(self):
        """Loads available projects from the scripts directory."""
        self.projects.clear()
        self.project_list.clear()
        for p in self.scripts_root.iterdir():
            if p.is_dir() and (p / "main.py").exists() and (p / "config.json").exists():
                self.projects.append(p.name)
        self.projects.sort()
        self.project_list.addItems(self.projects)

    def filter_projects(self, text):
        """Filters the project list based on the search input."""
        self.project_list.clear()
        filtered = [p for p in self.projects if text.lower() in p.lower()]
        self.project_list.addItems(filtered)

    def project_selected(self, project_name):
        """Handles project selection and loads its configuration."""
        self.output_console.clear()
        self.inputs_widgets.clear()
        self.run_btn.setEnabled(False)
        self.description_viewer.clear()
        if not project_name:
            self.clear_form()
            return

        config_path = self.scripts_root / project_name / "config.json"
        readme_path = self.scripts_root / project_name / "README.md"

        try:
            with open(config_path, "r") as f:
                self.current_config = json.load(f)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Unable to read config.json:\n{e}")
            self.clear_form()
            return

        try:
            with open(readme_path, "r") as f:
                readme_content = f.read()
                description_start = readme_content.find("## Description")
                if description_start != -1:
                    description_start += len("## Description")
                    description_end = readme_content.find("##", description_start)
                    description = readme_content[description_start:description_end].strip()
                    self.description_viewer.setText(description)
        except Exception as e:
            self.description_viewer.setText("No description available.")

        self.clear_form()
        inputs = self.current_config.get("inputs", [])

        for inp in inputs:
            label = inp.get("label", inp["name"])
            t = inp.get("type", "text")
            widget = None

            if t == "file":
                container = QWidget()
                h_layout = QHBoxLayout()
                h_layout.setContentsMargins(0, 0, 0, 0)
                container.setLayout(h_layout)

                line_edit = FileDropLineEdit()
                browse_btn = QPushButton("Browse")

                def browse_file():
                    filter_str = "All files (*)"
                    if "file_types" in inp:
                        exts = " ".join(f"*{e}" for e in inp["file_types"])
                        filter_str = f"Files ({exts})"
                    fname, _ = QFileDialog.getOpenFileName(self, "Select File", filter=filter_str)
                    if fname:
                        line_edit.setText(fname)
                browse_btn.clicked.connect(browse_file)
                h_layout.addWidget(line_edit)
                h_layout.addWidget(browse_btn)
                widget = container
                self.inputs_widgets[inp["name"]] = line_edit

            elif t == "folder":
                # Similar to file but open directory selector and allow folder drag-drop
                container = QWidget()
                h_layout = QHBoxLayout()
                h_layout.setContentsMargins(0, 0, 0, 0)
                container.setLayout(h_layout)

                line_edit = FileDropLineEdit()
                browse_btn = QPushButton("Browse")

                def browse_folder():
                    fname = QFileDialog.getExistingDirectory(self, "Select Folder")
                    if fname:
                        line_edit.setText(fname)

                browse_btn.clicked.connect(browse_folder)
                h_layout.addWidget(line_edit)
                h_layout.addWidget(browse_btn)
                widget = container
                self.inputs_widgets[inp["name"]] = line_edit

            elif t == "int":
                spin = QSpinBox()
                spin.setMinimum(inp.get("min", -2147483648))
                spin.setMaximum(inp.get("max", 2147483647))
                spin.setValue(inp.get("default", 0))
                widget = spin
                self.inputs_widgets[inp["name"]] = spin

            elif t == "float":
                double_spin = QDoubleSpinBox()
                double_spin.setMinimum(inp.get("min", -1e10))
                double_spin.setMaximum(inp.get("max", 1e10))
                double_spin.setDecimals(inp.get("decimals", 2))
                widget = double_spin
                self.inputs_widgets[inp["name"]] = double_spin

            elif t == "bool":
                check_box = QCheckBox()
                widget = check_box
                self.inputs_widgets[inp["name"]] = check_box

            else:
                line_edit = QLineEdit()
                line_edit.setText(inp.get("default", ""))
                widget = line_edit
                self.inputs_widgets[inp["name"]] = line_edit

            self.form_layout.addRow(label, widget)

        self.run_btn.setEnabled(True)

    def clear_form(self):
        """Clears the input form layout."""
        while self.form_layout.count():
            item = self.form_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        self.inputs_widgets.clear()

    def run_project(self):
        """Executes the selected project with its input parameters."""
        if not self.current_config:
            return

        params = {}
        for name, widget in self.inputs_widgets.items():
            if isinstance(widget, QLineEdit):
                params[name] = widget.text()
            elif isinstance(widget, QSpinBox):
                params[name] = widget.value()
            elif isinstance(widget, QDoubleSpinBox):
                params[name] = widget.value()
            elif isinstance(widget, QCheckBox):
                params[name] = widget.isChecked()
            else:
                params[name] = None

        project_name = self.project_list.currentItem().text()
        project_path = self.scripts_root / project_name
        input_json_path = project_path / "input_params.json"

        try:
            with open(input_json_path, "w") as f:
                json.dump(params, f, indent=2)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Unable to write input_params.json:\n{e}")
            return

        main_py = project_path / "main.py"
        if not main_py.exists():
            QMessageBox.critical(self, "Error", f"main.py not found in {main_py}")
            return

        self.output_console.clear()
        self.run_btn.setEnabled(False)

        cmd = [sys.executable, str(main_py), "--input_json", str(input_json_path)]

        self.worker_thread = WorkerThread(cmd)
        self.worker_thread.output_signal.connect(self.append_output)
        self.worker_thread.finished_signal.connect(self.on_finished)
        self.worker_thread.start()

    def append_output(self, text):
        """Appends output text to the console."""
        self.output_console.append(text)

    def on_finished(self, return_code):
        """Handles the completion of the project execution."""
        self.run_btn.setEnabled(True)
        if return_code == 0:
            self.append_output("\nProcess completed successfully.")
        else:
            self.append_output(f"\nProcess completed with error (code {return_code}).")
            # Check if the error is related to missing libraries
            if "ModuleNotFoundError" in self.output_console.toPlainText():
                self.append_output("\nIt seems some required libraries are missing. Please close the program and run 'setup_env.sh' or 'setup_env.bat' to install the missing dependencies.")

    def show_help(self):
        """Displays the help dialog with README content."""
        help_dialog = QDialog(self)
        help_dialog.setWindowTitle("Help")
        help_dialog.setMinimumSize(800, 600)

        layout = QVBoxLayout()

        help_text = QTextBrowser()

        readme_path = Path(__file__).parent / "README.md"
        try:
            with open(readme_path, "r") as f:
                markdown_content = f.read()
                html_content = markdown.markdown(markdown_content, extensions=['fenced_code', 'codehilite'])
                help_text.setHtml(html_content)
        except Exception as e:
            help_text.setText("Unable to load help content.")

        layout.addWidget(help_text)
        help_dialog.setLayout(layout)
        help_dialog.exec()

    def reload_scripts(self):
        """Reloads the list of available scripts."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Reload Scripts")
        dialog.setModal(True)

        layout = QVBoxLayout()
        label = QLabel("Do you want to reload scripts from local or remote?")
        layout.addWidget(label)

        button_layout = QHBoxLayout()
        local_button = QPushButton("Local")
        remote_button = QPushButton("Remote")

        def handle_local():
            self.load_projects()
            QMessageBox.information(self, "Reload", "Scripts have been reloaded successfully.")
            dialog.close()

        def handle_remote():
            loading_dialog = QDialog(self)
            loading_dialog.setWindowTitle("Pulling from remote repository...")
            loading_dialog.setModal(True)

            loading_layout = QVBoxLayout()
            loading_label = QLabel("Pulling updates from remote repository. Please wait...")
            loading_progress = QLabel("Loading...")
            loading_progress.setAlignment(Qt.AlignmentFlag.AlignCenter)
            loading_layout.addWidget(loading_label)
            loading_layout.addWidget(loading_progress)
            loading_dialog.setLayout(loading_layout)

            def perform_pull():
                try:
                    subprocess.run(["git", "pull"], check=True)
                except subprocess.CalledProcessError as e:
                    QMessageBox.critical(self, "Error", f"Failed to pull from remote repository:\n{e}")
                finally:
                    loading_dialog.close()

            QTimer.singleShot(0, perform_pull)
            loading_dialog.exec()

            self.load_projects()
            QMessageBox.information(self, "Reload", "Scripts have been reloaded successfully.")
            dialog.close()

        local_button.clicked.connect(handle_local)
        remote_button.clicked.connect(handle_remote)

        button_layout.addWidget(local_button)
        button_layout.addWidget(remote_button)
        layout.addLayout(button_layout)

        dialog.setLayout(layout)
        dialog.exec()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    base_path = Path(__file__).parent

    QFontDatabase.addApplicationFont(os.path.join(base_path, "assets/fonts/Poppins/Poppins-Regular.ttf"))
    QFontDatabase.addApplicationFont(os.path.join(base_path, "assets/fonts/Poppins/Poppins-Bold.ttf"))
    QFontDatabase.addApplicationFont(os.path.join(base_path, "assets/fonts/Poppins/Poppins-Italic.ttf"))
    app.setFont(QFont("Poppins"))

    stylesheet_path = base_path / "styles" / "styles.qss"
    with open(stylesheet_path, "r") as f:
        app.setStyleSheet(f.read())

    runner = ProjectRunner("scripts")
    runner.showMaximized()  # Usa showMaximized invece di showFullScreen
    sys.exit(app.exec())
