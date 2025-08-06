import numpy as np
import pyqtgraph.opengl as gl
import pyqtgraph as pg
from PyQt6.QtGui import QColor

def plot_room(view, Lx, Ly, Lz, axes_items, h=0.6, s=0.5, v=1.0, axis=None, order=1, mode_color=(0.33, 1.0, 1.0, 0.2)):
    view.clear()

    edges = [
        [(0, 0, 0), (Lx, 0, 0)],
        [(Lx, 0, 0), (Lx, Ly, 0)],
        [(Lx, Ly, 0), (0, Ly, 0)],

        [(0, Ly, 0), (0, 0, 0)],
        [(0, 0, Lz), (Lx, 0, Lz)],
        [(Lx, 0, Lz), (Lx, Ly, Lz)],

        [(Lx, Ly, Lz), (0, Ly, Lz)],
        [(0, Ly, Lz), (0, 0, Lz)],
        [(0, 0, 0), (0, 0, Lz)],
        
        [(Lx, 0, 0), (Lx, 0, Lz)],
        [(Lx, Ly, 0), (Lx, Ly, Lz)],
        [(0, Ly, 0), (0, Ly, Lz)],
    ]

    color = QColor.fromHsvF(h, s, v)
    r, g, b, a = color.redF(), color.greenF(), color.blueF(), color.alphaF()
    for start, end in edges:
        pts = np.array([start, end])
        plt = gl.GLLinePlotItem(pos=pts, color=(r, g, b, a), width=3, antialias=True)  # Increased width to 3
        view.addItem(plt)

    grid = gl.GLGridItem()
    grid.setSize(x=Lx, y=Ly)
    grid.setSpacing(x=1, y=1)
    grid.translate(Lx / 2, Ly / 2, 0)
    view.addItem(grid)

    # Add a semi-transparent floor with the same color as the room
    floor_pts = np.array([
        [0, 0, 0],
        [Lx, 0, 0],
        [Lx, Ly, 0],
        [0, Ly, 0]
    ])
    floor_faces = np.array([
        [0, 1, 2],
        [0, 2, 3]
    ])
    # Use the room color with transparency
    floor_r, floor_g, floor_b, _ = QColor.fromHsvF(h, s, v).getRgbF()
    floor_color = (floor_r, floor_g, floor_b, 0.3)  # Maintain transparency at 0.3
    floor_surface = gl.GLMeshItem(
        vertexes=floor_pts,
        faces=floor_faces,
        color=floor_color,
        smooth=False,
        drawEdges=False
    )
    floor_surface.setGLOptions('additive')  # Enable blending for transparency
    view.addItem(floor_surface)

    # Draw axial modes if an axis is selected
    if axis in ['x', 'y']:
        nx = 150
        x = np.linspace(0, Lx, nx) if axis == 'x' else np.linspace(0, Ly, nx)
        amplitude = np.abs(np.cos(order * np.pi * x / (Lx if axis == 'x' else Ly)))  # Ensure positive values
        z = amplitude * Lz  # Scale amplitude to oscillate between 0 and Lz

        # Extract mode color components
        mode_r, mode_g, mode_b, mode_alpha = QColor.fromHsvF(*mode_color[:3]).getRgbF()[:3] + (mode_color[3],)

        # Draw the two main lines that delineate the sinusoid
        for i in range(nx - 1):
            if axis == 'x':
                line_pts = np.array([[x[i], 0, z[i]], [x[i + 1], 0, z[i + 1]]])
                line_pts_top = np.array([[x[i], Ly, z[i]], [x[i + 1], Ly, z[i + 1]]])
            else:  # axis == 'y'
                line_pts = np.array([[0, x[i], z[i]], [0, x[i + 1], z[i + 1]]])
                line_pts_top = np.array([[Lx, x[i], z[i]], [Lx, x[i + 1], z[i + 1]]])

            # Add the bottom and top sinusoidal lines
            view.addItem(gl.GLLinePlotItem(pos=line_pts, color=(mode_r, mode_g, mode_b, mode_alpha), width=2, antialias=True))
            view.addItem(gl.GLLinePlotItem(pos=line_pts_top, color=(mode_r, mode_g, mode_b, mode_alpha), width=2, antialias=True))

        # Draw perpendicular lines connecting nodes and antinodes
        for i in range(nx):
            if axis == 'x':
                perp_pts = np.array([[x[i], 0, z[i]], [x[i], Ly, z[i]]])
            else:  # axis == 'y'
                perp_pts = np.array([[0, x[i], z[i]], [Lx, x[i], z[i]]])

            # Add the perpendicular lines
            view.addItem(gl.GLLinePlotItem(pos=perp_pts, color=(mode_r, mode_g, mode_b, mode_alpha), width=1, antialias=True))

    center = np.array([Lx / 2, Ly / 2, Lz / 2])
    view.opts['center'] = pg.Vector(center[0], center[1], center[2])

    for axis_item in axes_items:
        view.addItem(axis_item)
    """
    # --- Porta sulla parete y=0 (asse x) ---
    door_width = 0.77 * 2  # 1.54 m
    door_height = 2.2
    door_center_x = Lx / 2
    door_bottom_z = 0
    door_top_z = door_height
    door_left_x = door_center_x - door_width / 2
    door_right_x = door_center_x + door_width / 2

    # Bordi porta (rettangolo su y=0)
    door_edges = [
        [(door_left_x, 0, door_bottom_z), (door_right_x, 0, door_bottom_z)],  # base
        [(door_left_x, 0, door_top_z), (door_right_x, 0, door_top_z)],        # top
        [(door_left_x, 0, door_bottom_z), (door_left_x, 0, door_top_z)],      # sinistra
        [(door_right_x, 0, door_bottom_z), (door_right_x, 0, door_top_z)],    # destra
    ]
    for start, end in door_edges:
        pts = np.array([start, end])
        plt = gl.GLLinePlotItem(pos=pts, color=(r, g, b, a), width=3, antialias=True)
        view.addItem(plt)

    # Superficie porta (rettangolo su y=0)
    door_pts = np.array([
        [door_left_x, 0, door_bottom_z],
        [door_right_x, 0, door_bottom_z],
        [door_right_x, 0, door_top_z],
        [door_left_x, 0, door_top_z]
    ])
    door_faces = np.array([
        [0, 1, 2],
        [0, 2, 3]
    ])
    door_color = (floor_r, floor_g, floor_b, 0.2)
    door_surface = gl.GLMeshItem(
        vertexes=door_pts,
        faces=door_faces,
        color=door_color,
        smooth=False,
        drawEdges=False
    )
    door_surface.setGLOptions('additive')
    view.addItem(door_surface)
    """