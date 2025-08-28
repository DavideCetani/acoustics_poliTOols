import sys
import subprocess
import os
import locale
from PyQt6.QtWidgets import (
    QApplication, QDialog, QVBoxLayout, QPushButton, QTextEdit, QLineEdit, QMessageBox
)
from PyQt6.QtGui import QFont, QFontDatabase
from pathlib import Path

class GitManager(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Git Manager")
        self.setMinimumSize(600, 400)

        layout = QVBoxLayout()

        self.output_console = QTextEdit()
        self.output_console.setReadOnly(True)
        layout.addWidget(self.output_console)

        self.commit_message_input = QLineEdit()
        self.commit_message_input.setPlaceholderText("Enter commit message...")
        layout.addWidget(self.commit_message_input)

        pull_button = QPushButton("Pull")
        pull_button.clicked.connect(self.git_pull)
        layout.addWidget(pull_button)

        add_button = QPushButton("Add")
        add_button.clicked.connect(self.git_add)
        layout.addWidget(add_button)

        commit_button = QPushButton("Commit")
        commit_button.clicked.connect(self.git_commit)
        layout.addWidget(commit_button)

        push_button = QPushButton("Push")
        push_button.clicked.connect(self.git_push)
        layout.addWidget(push_button)

        self.setLayout(layout)

    def git_pull(self):
        self.run_git_command("git pull", "Pulling changes...")

    def git_add(self):
        self.run_git_command("git add --all", "Adding changes...")

    def git_commit(self):
        message = self.commit_message_input.text()
        if not message:
            QMessageBox.warning(self, "Error", "Commit message cannot be empty.")
            return
        self.run_git_command(f'git commit -m "{message}"', "Committing changes...")

    def git_push(self):
        self.run_git_command("git push", "Pushing changes...")

    def run_git_command(self, command, description):
        """
        Run a git command and append output to the console.
        Works on Windows, macOS and Linux with proper encoding handling.
        """
        try:
            process = subprocess.Popen(
                command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
            stdout, stderr = process.communicate()

            # Determine encoding
            if sys.platform.startswith("win"):
                encoding = locale.getpreferredencoding()  # Windows default code page
            else:
                encoding = "utf-8"

            stdout_decoded = stdout.decode(encoding, errors="replace")
            stderr_decoded = stderr.decode(encoding, errors="replace")

            if process.returncode == 0:
                self.output_console.append(f"{description} Success:\n{stdout_decoded}")
            else:
                self.output_console.append(f"{description} Failed:\n{stderr_decoded}")
        except Exception as e:
            self.output_console.append(f"Error executing {description}: {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Base path for the project
    base_path = Path(__file__).parent

    # Register the Poppins font if available
    fonts_path = base_path / "assets" / "fonts" / "Poppins"
    if fonts_path.exists():
        for font_file in ["Poppins-Regular.ttf", "Poppins-Bold.ttf", "Poppins-Italic.ttf"]:
            QFontDatabase.addApplicationFont(str(fonts_path / font_file))
        app.setFont(QFont("Poppins"))

    # Load .qss stylesheet if available
    stylesheet_path = base_path / "styles" / "styles.qss"
    if stylesheet_path.exists():
        with open(stylesheet_path, "r") as f:
            app.setStyleSheet(f.read())

    manager = GitManager()
    manager.exec()
    sys.exit(app.exec())
