from PyQt6 import QtWidgets
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

class LeftFrameContent:
    def __init__(self, parent, on_color_change, on_mode_color_change, on_temperature_change):
        # Create a vertical layout for the left frame
        self.layout = QtWidgets.QVBoxLayout(parent)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignTop)  # Align all widgets at the top

        # Add the "Room color:" label
        self.roomColorLabel = QtWidgets.QLabel("Room color:", parent)
        self.layout.addWidget(self.roomColorLabel)

        # Add the "H:" label and slider
        self.hRoomLayout = QtWidgets.QHBoxLayout()
        self.hRoomLabel = QtWidgets.QLabel("H:", parent)
        self.hRoomSlider = QtWidgets.QSlider(Qt.Orientation.Horizontal, parent)
        self.hRoomSlider.setRange(0, 360)  # Hue range
        self.hRoomSlider.setValue(216)  # Set initial value (0.6 * 360)
        self.hRoomLayout.addWidget(self.hRoomLabel)
        self.hRoomLayout.addWidget(self.hRoomSlider)
        self.layout.addLayout(self.hRoomLayout)

        # Add the "S:" label and slider
        self.sRoomLayout = QtWidgets.QHBoxLayout()
        self.sRoomLabel = QtWidgets.QLabel("S:", parent)
        self.sRoomSlider = QtWidgets.QSlider(Qt.Orientation.Horizontal, parent)
        self.sRoomSlider.setRange(0, 100)  # Saturation range
        self.sRoomSlider.setValue(50)  # Set initial value (0.5 * 100)
        self.sRoomLayout.addWidget(self.sRoomLabel)
        self.sRoomLayout.addWidget(self.sRoomSlider)
        self.layout.addLayout(self.sRoomLayout)

        # Add the "V:" label and slider
        self.vRoomLayout = QtWidgets.QHBoxLayout()
        self.vRoomLabel = QtWidgets.QLabel("V:", parent)
        self.vRoomSlider = QtWidgets.QSlider(Qt.Orientation.Horizontal, parent)
        self.vRoomSlider.setRange(0, 100)  # Value range
        self.vRoomSlider.setValue(100)  # Set initial value (1.0 * 100)
        self.vRoomLayout.addWidget(self.vRoomLabel)
        self.vRoomLayout.addWidget(self.vRoomSlider)
        self.layout.addLayout(self.vRoomLayout)

        # Add a separator below the last slider
        self.separator = QtWidgets.QFrame(parent)
        self.separator.setObjectName("separator")
        self.separator.setFrameShape(QtWidgets.QFrame.Shape.HLine)
        self.separator.setFrameShadow(QtWidgets.QFrame.Shadow.Sunken)
        self.separator.setFixedHeight(3)
        self.layout.addWidget(self.separator)

        # Add "Temperature" label and value
        self.temperatureLayout = QtWidgets.QHBoxLayout()
        self.temperatureLabel = QtWidgets.QLabel("Temperature:", parent)
        self.temperatureValueLabel = QtWidgets.QLabel("20.0 °C", parent)  # Initial value
        self.temperatureLayout.addWidget(self.temperatureLabel)
        self.temperatureLayout.addWidget(self.temperatureValueLabel)
        self.layout.addLayout(self.temperatureLayout)

        # Add "Units" slider
        self.unitsLayout = QtWidgets.QHBoxLayout()
        self.unitsLabel = QtWidgets.QLabel("Units:", parent)
        self.unitsSlider = QtWidgets.QSlider(Qt.Orientation.Horizontal, parent)
        self.unitsSlider.setRange(-50, 50)  # Range from -50 to 50
        self.unitsSlider.setValue(20)  # Initial value
        self.unitsSlider.setSingleStep(1)  # Step size of 1
        self.unitsLayout.addWidget(self.unitsLabel)
        self.unitsLayout.addWidget(self.unitsSlider)
        self.layout.addLayout(self.unitsLayout)

        # Add "Decimals" slider
        self.decimalsLayout = QtWidgets.QHBoxLayout()
        self.decimalsLabel = QtWidgets.QLabel("Decimals:", parent)
        self.decimalsSlider = QtWidgets.QSlider(Qt.Orientation.Horizontal, parent)
        self.decimalsSlider.setRange(0, 9)  # Range from 0 to 9
        self.decimalsSlider.setValue(0)  # Initial value
        self.decimalsSlider.setSingleStep(1)  # Step size of 1
        self.decimalsLayout.addWidget(self.decimalsLabel)
        self.decimalsLayout.addWidget(self.decimalsSlider)
        self.layout.addLayout(self.decimalsLayout)

        # Add "Speed:" label and value
        self.speedOfSoundLayout = QtWidgets.QHBoxLayout()
        self.speedOfSoundLabel = QtWidgets.QLabel("Speed:", parent)
        self.speedOfSoundValueLabel = QtWidgets.QLabel("343.6 m/s", parent)  # Initial value
        self.speedOfSoundLayout.addWidget(self.speedOfSoundLabel)
        self.speedOfSoundLayout.addWidget(self.speedOfSoundValueLabel)
        self.layout.addLayout(self.speedOfSoundLayout)

        # Add a second separator below the "Speed" section
        self.separator2 = QtWidgets.QFrame(parent)
        self.separator2.setObjectName("separator2")
        self.separator2.setFrameShape(QtWidgets.QFrame.Shape.HLine)
        self.separator2.setFrameShadow(QtWidgets.QFrame.Shadow.Sunken)
        self.separator2.setFixedHeight(5)  # Explicitly set the height to match the first separator
        self.layout.addWidget(self.separator2)

        # Add "View axial modes:" label
        self.viewAxialModesLabel = QtWidgets.QLabel("View axial modes:", parent)
        self.layout.addWidget(self.viewAxialModesLabel)

        # Add a three-state button for axis selection
        self.axisButton = QtWidgets.QPushButton("No axis", parent)
        self.axisButton.setCheckable(True)
        self.axisButton.clicked.connect(self.toggle_axis_state)
        self.layout.addWidget(self.axisButton)

        # Add a discrete slider for mode selection
        self.modeSliderLayout = QtWidgets.QHBoxLayout()
        self.modeSliderLabel = QtWidgets.QLabel("Mode:", parent)
        self.modeSlider = QtWidgets.QSlider(Qt.Orientation.Horizontal, parent)
        self.modeSlider.setRange(1, 15)  # Values from 1 to 10
        self.modeSlider.setValue(1)  # Default value
        self.modeSlider.setSingleStep(1)  # Step size of 1
        self.modeSlider.setEnabled(False)  # Disabled by default
        self.modeSliderValueLabel = QtWidgets.QLabel("1", parent)  # Label to display the selected mode
        self.modeSliderLayout.addWidget(self.modeSliderLabel)
        self.modeSliderLayout.addWidget(self.modeSlider)
        self.modeSliderLayout.addWidget(self.modeSliderValueLabel)
        self.layout.addLayout(self.modeSliderLayout)

        # Store the callback for color changes
        self.on_color_change = on_color_change

        # Do not call self.update_color() here to avoid premature calls to the callback
        self.update_temperature_and_speed()

        # Connect sliders to update_color
        self.hRoomSlider.valueChanged.connect(self.update_color)
        self.sRoomSlider.valueChanged.connect(self.update_color)
        self.vRoomSlider.valueChanged.connect(self.update_color)

        # Connect sliders to update temperature, speed of sound, and slider colors
        self.unitsSlider.valueChanged.connect(self.update_temperature_and_speed)
        self.decimalsSlider.valueChanged.connect(self.update_temperature_and_speed)

        # Connect the slider to update the mode value label
        self.modeSlider.valueChanged.connect(self.update_mode_value_label)

        # Add "Mode color:" label
        self.modeColorLabel = QtWidgets.QLabel("Mode color:", parent)
        self.layout.addWidget(self.modeColorLabel)

        # Add the "H:" label and slider for mode color
        self.hModeLayout = QtWidgets.QHBoxLayout()
        self.hModeLabel = QtWidgets.QLabel("H:", parent)
        self.hModeSlider = QtWidgets.QSlider(Qt.Orientation.Horizontal, parent)
        self.hModeSlider.setRange(0, 360)  # Hue range
        self.hModeSlider.setValue(int(0.49 * 360))  # Default H = 0.49
        self.hModeLayout.addWidget(self.hModeLabel)
        self.hModeLayout.addWidget(self.hModeSlider)
        self.layout.addLayout(self.hModeLayout)

        # Add the "S:" label and slider for mode color
        self.sModeLayout = QtWidgets.QHBoxLayout()
        self.sModeLabel = QtWidgets.QLabel("S:", parent)
        self.sModeSlider = QtWidgets.QSlider(Qt.Orientation.Horizontal, parent)
        self.sModeSlider.setRange(0, 100)  # Saturation range
        self.sModeSlider.setValue(int(0.72 * 100))  # Default S = 0.72
        self.sModeLayout.addWidget(self.sModeLabel)
        self.sModeLayout.addWidget(self.sModeSlider)
        self.layout.addLayout(self.sModeLayout)

        # Add the "V:" label and slider for mode color
        self.vModeLayout = QtWidgets.QHBoxLayout()
        self.vModeLabel = QtWidgets.QLabel("V:", parent)
        self.vModeSlider = QtWidgets.QSlider(Qt.Orientation.Horizontal, parent)
        self.vModeSlider.setRange(0, 100)  # Value range
        self.vModeSlider.setValue(int(0.83 * 100))  # Default V = 0.83
        self.vModeLayout.addWidget(self.vModeLabel)
        self.vModeLayout.addWidget(self.vModeSlider)
        self.layout.addLayout(self.vModeLayout)

        # Store the callback for mode color changes
        self.on_mode_color_change = on_mode_color_change

        # Do not call self.update_mode_color() here to avoid premature calls
        # Connect sliders to update mode color
        self.hModeSlider.valueChanged.connect(self.update_mode_color)
        self.sModeSlider.valueChanged.connect(self.update_mode_color)
        self.vModeSlider.valueChanged.connect(self.update_mode_color)

        # Connect temperature slider to update the bottom frame in real-time
        self.unitsSlider.valueChanged.connect(self.propagate_temperature)
        self.decimalsSlider.valueChanged.connect(self.propagate_temperature)

        # Store the callback for temperature changes
        self.on_temperature_change = on_temperature_change

    def get_current_mode_color(self):
        """Retrieve the current mode color based on the sliders."""
        h = self.hModeSlider.value() / 360.0
        s = self.sModeSlider.value() / 100.0
        v = self.vModeSlider.value() / 100.0
        return QColor.fromHsvF(h, s, v)

    def initialize_color(self):
        """Initialize the color after the parent is fully constructed."""
        self.update_color()

    def initialize_mode_color(self):
        """Initialize the mode color after the parent is fully constructed."""
        self.update_mode_color()

    def update_temperature_and_speed(self):
        """Update the temperature label, speed of sound, and slider handle colors based on slider values."""
        # Calculate the combined temperature
        sign = -1 if self.unitsSlider.value() < 0 else 1
        temperature = abs(self.unitsSlider.value()) + (self.decimalsSlider.value() / 10.0)
        temperature *= sign
        self.temperatureValueLabel.setText(f"{temperature:.1f} °C")

        # Calculate the speed of sound
        speed_of_sound = 331.6 + 0.6 * temperature
        self.speedOfSoundValueLabel.setText(f"{speed_of_sound:.1f} m/s")

        # Update slider handle colors based on temperature
        self.update_slider_colors(temperature)

    def update_slider_colors(self, temperature):
        """Update the colors of the slider handles based on the temperature using extended interpolation."""
        # Define icy blue, white, and bright red in RGB
        icy_blue = (173, 216, 230)  # Light cyan-like blue (R, G, B)
        white = (255, 255, 255)  # White (R, G, B)
        bright_red = (255, 40, 0)  # Bright red (R, G, B)

        if temperature <= -50:
            r, g, b = icy_blue
        elif temperature < 0:
            # Interpolate between icy blue and white
            ratio = (temperature + 50) / 50  # Normalize temperature to range 0-1
            r = int(icy_blue[0] + ratio * (white[0] - icy_blue[0]))
            g = int(icy_blue[1] + ratio * (white[1] - icy_blue[1]))
            b = int(icy_blue[2] + ratio * (white[2] - icy_blue[2]))
        elif temperature >= 50:
            r, g, b = bright_red
        else:
            # Interpolate between white and bright red
            ratio = temperature / 50  # Normalize temperature to range 0-1
            r = int(white[0] + ratio * (bright_red[0] - white[0]))
            g = int(white[1] + ratio * (bright_red[1] - white[1]))
            b = int(white[2] + ratio * (bright_red[2] - white[2]))

        # Convert RGB to hex format
        rgb_hex = f"#{r:02x}{g:02x}{b:02x}"
        self.unitsSlider.setStyleSheet(f"QSlider::handle:horizontal {{ background: {rgb_hex}; }}")
        self.decimalsSlider.setStyleSheet(f"QSlider::handle:horizontal {{ background: {rgb_hex}; }}")

    def update_color(self):
        """Update the color based on slider values and update slider handle and separator styles."""
        h = self.hRoomSlider.value() / 360.0  # Normalize H to 0-1
        s = self.sRoomSlider.value() / 100.0  # Normalize S to 0-1
        v = self.vRoomSlider.value() / 100.0  # Normalize V to 0-1
        color = QColor.fromHsvF(h, s, v)
        self.on_color_change(color)

        # Update slider handle styles dynamically
        rgb = color.name()  # Get the color in hex format
        self.hRoomSlider.setStyleSheet(f"QSlider::handle:horizontal {{ background: {rgb}; }}")
        self.sRoomSlider.setStyleSheet(f"QSlider::handle:horizontal {{ background: {rgb}; }}")
        self.vRoomSlider.setStyleSheet(f"QSlider::handle:horizontal {{ background: {rgb}; }}")

        # Update separator color dynamically
        self.separator.setStyleSheet(f"background-color: {rgb};")
        self.separator2.setStyleSheet(f"background-color: {rgb};")

    def toggle_axis_state(self):
        """Cycle through the three states of the axis button and enable/disable the slider."""
        current_text = self.axisButton.text()
        if current_text == "No axis":
            self.axisButton.setText("Axis: X")
            self.modeSlider.setEnabled(True)
        elif current_text == "Axis: X":
            self.axisButton.setText("Axis: Y")
            self.modeSlider.setEnabled(True)
        else:  # current_text == "Axis: Y"
            self.axisButton.setText("No axis")
            self.modeSlider.setEnabled(False)

    def update_mode_value_label(self):
        """Update the label to display the current mode value."""
        self.modeSliderValueLabel.setText(str(self.modeSlider.value()))

    def update_mode_color(self):
        """Update the mode color based on HSV slider values."""
        h = self.hModeSlider.value() / 360.0  # Normalize H to 0-1
        s = self.sModeSlider.value() / 100.0  # Normalize S to 0-1
        v = self.vModeSlider.value() / 100.0  # Normalize V to 0-1
        color = QColor.fromHsvF(h, s, v)
        
        # Update slider handle styles dynamically
        rgb = color.name()  # Get the color in hex format
        self.hModeSlider.setStyleSheet(f"QSlider::handle:horizontal {{ background: {rgb}; }}")
        self.sModeSlider.setStyleSheet(f"QSlider::handle:horizontal {{ background: {rgb}; }}")
        self.vModeSlider.setStyleSheet(f"QSlider::handle:horizontal {{ background: {rgb}; }}")

        # Call the callback to update the mode color in the plot
        self.on_mode_color_change(color)

    def propagate_temperature(self):
        """Propagate the temperature to the bottom frame."""
        sign = -1 if self.unitsSlider.value() < 0 else 1
        temperature = abs(self.unitsSlider.value()) + (self.decimalsSlider.value() / 10.0)
        temperature *= sign
        self.on_temperature_change(temperature)
