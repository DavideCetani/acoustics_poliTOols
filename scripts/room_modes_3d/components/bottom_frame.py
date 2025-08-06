from PyQt6 import QtWidgets  # Import QtWidgets
from PyQt6.QtWidgets import QFrame, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QLabel
from PyQt6.QtCore import Qt, QTimer
import numpy as np
import sounddevice as sd

class BottomFrameContent(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        # Set up a vertical layout
        layout = QVBoxLayout(self)
        self.setLayout(layout)

        # Create a table with 4 rows and 2 columns
        self.tableWidget = QTableWidget(4, 2, self)
        self.tableWidget.setHorizontalHeaderLabels(["Property", "Value"])
        self.tableWidget.verticalHeader().setVisible(False)  # Hide row headers
        self.tableWidget.horizontalHeader().setStretchLastSection(True)  # Stretch last column
        self.tableWidget.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)  # Make table read-only

        # Set the minimum width for the first column
        self.tableWidget.horizontalHeader().setMinimumSectionSize(250)
        self.tableWidget.horizontalHeader().setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeMode.Fixed)

        # Add the table to the layout
        layout.addWidget(self.tableWidget)

        # Add a horizontal layout for play button
        self.audioControlLayout = QtWidgets.QHBoxLayout()
        self.audioControlLayout.setContentsMargins(0, 0, 0, 0)

        # Add play button
        self.playButton = QPushButton("Play", self)
        self.playButton.setVisible(False)  # Hidden by default
        # self.playButton.clicked.connect(self.handle_play_button)  # Commented out for now
        self.audioControlLayout.addWidget(self.playButton)

        # Timer to re-enable the play button
        self.playButtonTimer = QTimer(self)
        self.playButtonTimer.setSingleShot(True)
        self.playButtonTimer.timeout.connect(self.enable_play_button)

        # Add the audio control layout to the main layout
        layout.addLayout(self.audioControlLayout)

        # Initialize table data
        self.dimension = None
        self.mode_order = 1
        self.room_dimensions = (3.0, 3.0, 2)  # Default room dimensions (Lx, Ly, Lz)
        self.current_frequency = None  # Initialize current frequency
        self.temperature = 20  # Default temperature in Celsius
        self.update_table()

    def handle_play_button(self):
        """Handle the play button click."""
        self.playButton.setEnabled(False)  # Disable the button
        self.playButtonTimer.start(3000)
        self.play_sine_wave(self.current_frequency)  # Start playing the sine wave

    def enable_play_button(self):
        """Re-enable the play button."""
        self.playButton.setEnabled(True)

    def set_dimension(self, dimension):
        """Set the selected dimension ('x', 'y', or None) and update the table."""
        self.dimension = dimension
        self.update_table()

        # Hide the play button for now
        self.playButton.setVisible(False)

    def set_mode_order(self, mode_order):
        """Set the mode order and update the table."""
        self.mode_order = mode_order
        self.update_table()

    def set_room_dimensions(self, Lx, Ly, Lz):
        """Set the room dimensions and update the table."""
        self.room_dimensions = (Lx, Ly, Lz)
        self.update_table()

    def set_temperature(self, temperature):
        """Set the temperature and update the table."""
        self.temperature = temperature
        self.update_table()

    def update_table(self):
        """Update the table content based on the current dimension, mode order, room dimensions, and temperature."""
        if not self.dimension:
            # Clear the table if no axis is selected
            self.tableWidget.clearContents()
            self.current_frequency = None  # Reset current frequency
            return

        # Calculate speed of sound based on temperature
        c = 331.3 + 0.606 * self.temperature  # Speed of sound in air [m/s]
        Lx, Ly, Lz = self.room_dimensions  # Room dimensions [m]
        L = Lx if self.dimension == 'x' else Ly

        # Calculate resonance frequency, wavelength, antinodes, and nodes
        wavelength = 2 * L / self.mode_order
        frequency = c / wavelength
        self.current_frequency = frequency  # Update current frequency
        antinodes = [i * wavelength / 2 for i in range(self.mode_order + 1)]
        nodes = [(i + 0.5) * wavelength / 2 for i in range(self.mode_order)]

        # Update table content
        table_data = [
            ["Resonance Frequency [Hz]", f"{frequency:.2f}"],
            ["Wavelength [m]", f"{wavelength:.2f}"],
            ["Antinodes [m]", ", ".join(f"{antinodes:.2f}" for antinodes in antinodes)],
            ["Nodes [m]", ", ".join(f"{nodes:.2f}" for nodes in nodes)],
        ]

        for row, (property_name, value) in enumerate(table_data):
            self.tableWidget.setItem(row, 0, QTableWidgetItem(property_name))
            self.tableWidget.setItem(row, 1, QTableWidgetItem(value))

    def play_sine_wave(self, frequency):
        """
        Play a sine wave at the given frequency with fade-in and fade-out.
        :param frequency: The frequency of the sine wave in Hz.
        """
        if frequency is None:
            print("No frequency to play.")
            return

        duration = 2.5  # Duration in seconds
        sample_rate = 44100  # Sampling rate in Hz

        # Generate time array
        t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)

        # Generate sine wave
        sine_wave = np.sin(2 * np.pi * frequency * t)

        # Apply fade-in and fade-out
        fade_duration = 0.2  # Duration of fade-in and fade-out in seconds
        fade_samples = int(sample_rate * fade_duration)
        fade_in = np.linspace(0, 1, fade_samples)
        fade_out = np.linspace(1, 0, fade_samples)
        envelope = np.ones_like(sine_wave)
        envelope[:fade_samples] = fade_in
        envelope[-fade_samples:] = fade_out
        sine_wave *= envelope

        # Play the sine wave
        sd.play(sine_wave, samplerate=sample_rate)
        sd.wait()  # Wait until the sound finishes playing