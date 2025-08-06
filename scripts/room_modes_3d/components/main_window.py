from PyQt6.QtCore import QTimer, Qt  # Added Qt for key constants
from PyQt6 import QtWidgets
from PyQt6.QtGui import QKeyEvent
from ui.ui_room_modes import Ui_MainWindow
import pyqtgraph.opengl as gl
import pyqtgraph as pg
from plots.room_plot import plot_room
from components.gizmo import create_axes
from components.left_frame import LeftFrameContent
from components.bottom_frame import BottomFrameContent

class MainWindow(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        
        # Create and add the new GLViewWidget
        self.modelView = gl.GLViewWidget(parent=self.centralwidget)
        self.verticalLayout.addWidget(self.modelView)
        self.modelView.setSizePolicy(pg.QtWidgets.QSizePolicy.Policy.Expanding,
                                     pg.QtWidgets.QSizePolicy.Policy.Expanding)
        self.modelView.setCameraPosition(distance=10, elevation=17, azimuth=295)
        self.modelView.mouseDoubleClickEvent = self.reset_view

        # Initialize axes before creating LeftFrameContent
        self.axes_items = create_axes(self.modelView)
        self.add_grid()

        # Initialize the content of the left frame with callbacks
        self.leftFrameContent = LeftFrameContent(
            self.leftFrame,
            self.on_color_change,
            self.on_mode_color_change,
            self.on_temperature_change
        )

        # Defer the initial color initialization to avoid premature calls
        QTimer.singleShot(0, self.leftFrameContent.initialize_color)

        # Initialize color attributes
        self.h = 0.6
        self.s = 0.5
        self.v = 1.0

        # Initialize mode color attributes
        self.mode_h = 0.49  # Default H = 0.49
        self.mode_s = 0.72  # Default S = 0.72
        self.mode_v = 0.83  # Default V = 0.83
        self.mode_alpha = 1.0  # Default Alpha = 1.0

        # Connect value changes in spin boxes to update the plot
        self.lxBox.valueChanged.connect(self.update_room_dimensions)
        self.lyBox.valueChanged.connect(self.update_room_dimensions)
        self.lzBox.valueChanged.connect(self.update_room_dimensions)

        # Connect the axis button and mode slider to update the plot
        self.leftFrameContent.axisButton.clicked.connect(self.update_room_modes)
        self.leftFrameContent.modeSlider.valueChanged.connect(self.update_room_modes)

        self.adjustSplitter()
        self.showFullScreen()

        # Ensure the main window accepts focus and key events
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.centralwidget.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        # Override the modelView mouse press event to refocus the main window
        self.modelView.mousePressEvent = self.refocus_main_window

        # Timer for continuous zooming
        self.zoom_timer = QTimer()
        self.zoom_timer.timeout.connect(self.perform_zoom)
        self.zoom_direction = None  # "in" or "out"
        
        # Defer the initial mode color initialization to avoid premature calls
        QTimer.singleShot(0, self.leftFrameContent.initialize_mode_color)

        # Defer the initial plot to ensure all attributes are initialized
        QTimer.singleShot(0, self.plot_room)

        # Sostituisci il frame inferiore con BottomFrameContent
        self.bottomFrameContent = BottomFrameContent(self.bottomFrame)
        bottom_layout = QtWidgets.QVBoxLayout(self.bottomFrame)  # Assicurati che il layout sia impostato
        bottom_layout.setContentsMargins(0, 0, 0, 0)  # Rimuovi margini per un layout pulito
        bottom_layout.addWidget(self.bottomFrameContent)  # Aggiungi il contenuto al layout

        # Connect axis button and mode slider to update the table
        self.leftFrameContent.axisButton.clicked.connect(self.update_table_dimension)
        self.leftFrameContent.modeSlider.valueChanged.connect(self.update_table_mode_order)

    def adjustSplitter(self):
        # Imposta il frame sinistro al massimo di 250px e il frame inferiore chiuso di default
        self.leftFrame.setMaximumWidth(250)
        self.bottomFrame.setMaximumHeight(300)
        QTimer.singleShot(0, lambda: self.horizontalSplitter.setSizes([250, 1]))  # Frame sinistro a 250px
        QTimer.singleShot(0, lambda: self.verticalSplitter.setSizes([1, 0]))  # Frame inferiore chiuso di default

    def add_grid(self):
        grid = gl.GLGridItem()
        grid.setSize(10, 10)
        grid.setSpacing(1, 1)
        self.modelView.addItem(grid)

    def plot_room(self):
        """Plot the room with the current dimensions, color, and axial modes."""
        axis = None
        if self.leftFrameContent.axisButton.text() == "Axis: X":
            axis = 'x'
        elif self.leftFrameContent.axisButton.text() == "Axis: Y":
            axis = 'y'

        plot_room(
            self.modelView,
            self.lxBox.value(),
            self.lyBox.value(),
            self.lzBox.value(),
            self.axes_items,
            self.h,
            self.s,
            self.v,
            axis=axis,
            order=self.leftFrameContent.modeSlider.value(),
            mode_color=(self.mode_h, self.mode_s, self.mode_v, self.mode_alpha)
        )

    def update_room_dimensions(self):
        """Update the room dimensions and propagate changes to the bottom frame."""
        Lx = self.lxBox.value()
        Ly = self.lyBox.value()
        Lz = self.lzBox.value()
        self.bottomFrameContent.set_room_dimensions(Lx, Ly, Lz)
        self.plot_room()

    def reset_view(self, event):
        """Reset the camera view to the default position."""
        self.modelView.setCameraPosition(distance=10)

    def on_color_change(self, color):
        """Callback to update the model's color."""
        self.h, self.s, self.v, _ = color.getHsvF()
        # print(f"Updated room color - H: {self.h:.2f}, S: {self.s:.2f}, V: {self.v:.2f}")
        self.plot_room()

    def on_mode_color_change(self, color, alpha=1.0):
        """Callback to update the mode color."""
        self.mode_h, self.mode_s, self.mode_v, _ = color.getHsvF()
        self.mode_alpha = alpha
        # print(f"Updated mode color - H: {self.mode_h:.2f}, S: {self.mode_s:.2f}, V: {self.mode_v:.2f}, Alpha: {self.mode_alpha:.2f}")
        self.plot_room()

    def on_temperature_change(self, temperature):
        """Callback to handle temperature changes."""
        self.bottomFrameContent.set_temperature(temperature)

    def keyPressEvent(self, event: QKeyEvent):
        """Handle key press events for continuous zooming."""
        if event.key() == Qt.Key.Key_Plus:
            self.zoom_direction = "in"
            if not self.zoom_timer.isActive():
                self.zoom_timer.start(30)  # Adjust interval for smoothness
        elif event.key() == Qt.Key.Key_Minus:
            self.zoom_direction = "out"
            if not self.zoom_timer.isActive():
                self.zoom_timer.start(30)
        else:
            super().keyPressEvent(event)

    def keyReleaseEvent(self, event: QKeyEvent):
        """Stop zooming when the key is released."""
        if event.key() in (Qt.Key.Key_Plus, Qt.Key.Key_Minus):
            self.zoom_timer.stop()
            self.zoom_direction = None
        else:
            super().keyReleaseEvent(event)

    def perform_zoom(self):
        """Perform zoom based on the current zoom direction."""
        if self.zoom_direction == "in":
            self.zoom(0.95)  # Adjust factor for faster/slower zoom
        elif self.zoom_direction == "out":
            self.zoom(1.05)

    def zoom(self, factor):
        """Adjust the camera distance by a zoom factor."""
        current_distance = self.modelView.opts['distance']
        self.modelView.setCameraPosition(distance=current_distance * factor)

    def refocus_main_window(self, event):
        """Refocus the main window when the modelView is clicked."""
        self.setFocus()
        super(gl.GLViewWidget, self.modelView).mousePressEvent(event)

    def update_room_modes(self):
        """Update the room plot when the axis or mode order changes."""
        self.plot_room()

    def update_table_dimension(self):
        """Update the table dimension based on the axis button state."""
        current_text = self.leftFrameContent.axisButton.text()
        if current_text == "Axis: X":
            self.bottomFrameContent.set_dimension('x')
        elif current_text == "Axis: Y":
            self.bottomFrameContent.set_dimension('y')
        else:  # "No axis"
            self.bottomFrameContent.set_dimension(None)

    def update_table_mode_order(self):
        """Update the table mode order based on the mode slider value."""
        self.bottomFrameContent.set_mode_order(self.leftFrameContent.modeSlider.value())