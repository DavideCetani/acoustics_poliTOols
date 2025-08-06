import sys
import os
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, QPushButton, QFrame, QScrollArea
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFontDatabase, QFont
import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile

class FFTVisualizer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FFT Visualizer")
        self.setGeometry(100, 100, 800, 600)

        # Main widget and layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        # Drag-and-drop area
        self.drop_area = QFrame()
        self.drop_area.setFrameStyle(QFrame.Shape.StyledPanel)
        self.drop_area.setObjectName("dropArea")
        self.drop_area.setAcceptDrops(True)
        self.drop_area.setMinimumHeight(100)
        self.drop_area.setLayout(QVBoxLayout())

        self.drop_label = QLabel("Drag and drop .wav, .aiff, or .aif files here")
        self.drop_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.drop_label.setObjectName("dropLabel")
        self.drop_area.layout().addWidget(self.drop_label)

        self.layout.addWidget(self.drop_area)

        # Scroll area for file panels
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setObjectName("scrollArea")
        self.scroll_content = QWidget()
        self.scroll_content.setObjectName("scrollContent")
        self.scroll_content.setLayout(QVBoxLayout())
        self.scroll_area.setWidget(self.scroll_content)

        self.layout.addWidget(self.scroll_area)

        # List to store file panels
        self.file_panels = []
        self.paths = []

        # Load stylesheet
        self.load_stylesheet()

        fft_button = QPushButton("FFT Plot")
        fft_button.setObjectName("fftButton")
        self.layout.addWidget(fft_button)

        fft_button.clicked.connect(self.plot_fft)

    def load_stylesheet(self):
        stylesheet_path = os.path.join(os.path.dirname(__file__), "styles.qss")
        if os.path.exists(stylesheet_path):
            with open(stylesheet_path, "r") as file:
                self.setStyleSheet(file.read())
        else:
            print(f"Stylesheet not found at {stylesheet_path}")

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if file_path.endswith(('.wav', '.aiff', '.aif')):
                self.add_file_panel(file_path)

    def add_file_panel(self, file_path):
        file_name = os.path.basename(file_path)

        panel = QFrame()
        panel.setObjectName("filePanel")
        panel_layout = QVBoxLayout(panel)

        label = QLabel(file_name)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        remove_button = QPushButton("Remove")
        remove_button.clicked.connect(lambda: self.remove_file_panel(panel))

        panel_layout.addWidget(label)
        panel_layout.addWidget(remove_button)

        self.scroll_content.layout().addWidget(panel)
        self.file_panels.append(panel)
        self.paths.append(os.path.abspath(file_path))

    def remove_file_panel(self, panel):
        # Find the index of the panel to remove the corresponding path
        index = self.file_panels.index(panel)
        self.scroll_content.layout().removeWidget(panel)
        panel.deleteLater()
        self.file_panels.pop(index)
        self.paths.pop(index)

    def plot_fft(self):
        if not self.file_panels:
            print("No files to plot.")
            return

        plt.figure(figsize=(10, 6))

        for file_path, panel in zip(self.paths, self.file_panels):
            label = panel.findChild(QLabel)
            file_name = label.text()

            try:
                sample_rate, data = wavfile.read(file_path)
                if data.ndim > 1:  # Stereo to mono
                    data = np.mean(data, axis=1)

                if len(data) == 0:
                    print(f"File {file_name} is empty.")
                    continue

                fft_data = np.fft.rfft(data)
                freqs = np.fft.rfftfreq(len(data), d=1/sample_rate)

                plt.plot(freqs, np.abs(fft_data), label=file_name)
            except Exception as e:
                print(f"Error processing {file_name}: {e}")

        plt.xscale('log')
        plt.xlim(20, 20000)
        plt.xticks([50, 100, 500, 1000, 2000, 5000, 10000, 20000], labels=["50", "100", "500", "1k", "2k", "5k", "10k", "20k"])
        plt.xlabel("Frequency (Hz)")
        plt.ylabel("Amplitude")
        plt.title("FFT Plot")
        plt.legend(loc="upper right", fontsize=10)
        plt.grid(True, which="both", linestyle="--", linewidth=0.5)
        plt.show()

if __name__ == "__main__":
    app = QApplication.instance() or QApplication(sys.argv)
    window = FFTVisualizer()
    window.show()
    sys.exit(app.exec())
