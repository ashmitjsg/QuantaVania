"""Engine configuration: window, sizes, colors, layers, and circuit-grid constants.

Pure tunables and enums with no game *content* (that lives in game_data.py). Kept
separate from content so display/layout can be tweaked without touching level
dialogues, editor tiles, or QUBO parameter ranges. Re-exported by settings.py.
"""

# general setup
TILE_SIZE = 64
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
ANIMATION_SPEED = 8
# Restrict the player from drawing another object (tree) right after placing one,
# to avoid spawning thousands of objects while dragging the mouse.
OBJECT_PLACING_DELAY_TIME = 400
GRAVITY = 4

'''
NEIGHBOR CODE IS SET AS:

    H A B
    G @ C
    F E D

where @ is the target cell whose neighbors are to be referred
'''
NEIGHBOR_DIRECTIONS = {
    'A': (0, -1),
    'B': (1, -1),
    'C': (1, 0),
    'D': (1, 1),
    'E': (0, 1),
    'F': (-1, 1),
    'G': (-1, 0),
    'H': (-1, -1),
}

LEVEL_LAYERS = {
    'clouds': 1,
    'ocean': 2,
    'bg': 3,
    'water': 4,
    'main': 5,
}

# colors
SKY_COLOR = '#27005d'
SEA_COLOR = '#92a9ce'
HORIZON_COLOR = '#f5f1de'
HORIZON_TOP_COLOR = '#d1aa9d'
LINE_COLOR = 'black'
BUTTON_BG_COLOR = '#33323d'
BUTTON_LINE_COLOR = '#f5f1de'
STATS_TEXT_COLOR = '#ffffff'
HEALTH_BAR_COLOR = '#7d3a47'
SHIELD_BAR_COLOR = '#4b527e'
QUANTUM_CIRCUIT_BG_COLOR = '#444654'
QUANTUM_CIRCUIT_WIRE_COLOR = '#ffffff'
QUANTUM_GATE_PHASE_COLOR = '#97ad40'
DIALOG_TEXT_COLOR = '#000000'

# player settings
PLAYER_SPEED = 300

# buttons
BUTTON_SIZE = 50
BUTTON_MARGIN = 6

# Overworld
OVERWORLD_NODE_POSITIONS = [(110, 400), (300, 220), (480, 610), (610, 350), (880, 210), (1050, 400)]

# Saving Levels Settings
SAVE_FILE_EXTENSION = '.qvania'
SAVE_FOLDER_NAME = 'saved_levels'

# The packaged story levels (level_0..level_4). Anything at/after this index is a
# player-built custom level, which is always unlocked/playable.
DEFAULT_LEVEL_COUNT = 5

# Quantum circuit grid gate codes (kept in sync with qcge.configs.GATES)
GATES = {
    'EMPTY': 0,
    'IDENTITY': 1,
    'X': 2,
    'Y': 3,
    'Z': 4,
    'S': 5,
    'SDG': 6,
    'T': 7,
    'TDG': 8,
    'H': 9,
    'SWAP': 10,
    'CTRL': 11,  # "control" part of a multi-qubit gate
    'CTRL_LINE': 12,  # vertical line between a gate and its control/swap part
}

QUANTUM_CIRCUIT_TILE_SIZE = 36
GATE_TILE_WIDTH = 24
GATE_TILE_HIEGHT = 24
WIRE_LINE_WIDTH = 1

QUANTUM_CIRCUIT_MARKER_MOVE_LEFT = 1
QUANTUM_CIRCUIT_MARKER_MOVE_RIGHT = 2
QUANTUM_CIRCUIT_MARKER_MOVE_UP = 3
QUANTUM_CIRCUIT_MARKER_MOVE_DOWN = 4
