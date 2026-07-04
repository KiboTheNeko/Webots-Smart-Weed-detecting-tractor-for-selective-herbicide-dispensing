from controller import Supervisor
import random

# ------------------------
# INIT SUPERVISOR
# ------------------------
sup = Supervisor()
timestep = int(sup.getBasicTimeStep())

root = sup.getRoot()
children = root.getField("children")

emitter = sup.getDevice("emitter")
emitter.setChannel(1)

# ------------------------
# FIELD CONFIG
# ------------------------
COLS = 4
ROWS = 18
TILE_SIZE = 0.5
TILE_Z = -0.06  # slightly above arena floor

START_X = -((COLS - 1) * TILE_SIZE) / 2
START_Y = -((ROWS - 1) * TILE_SIZE) / 2

# ------------------------
# TEXTURES (RELATIVE TO Tile.proto)
# ------------------------
textures = {
    "soil": [
        "../textures/soil/19.jpg",
        "../textures/soil/22.jpg"
    ],
    "crop": [
        "../textures/crop/MAX_0004_5.jpg"
    ],
    "weed": [
        "../textures/weed/agri_0_3.jpg",
        "../textures/weed/agri_0_24.jpg"
    ]
}

# ------------------------
# TILE SPAWNER
# ------------------------
def spawn_tile(x, y, label):
    tex = random.choice(textures[label])
    proto = f"""
Tile {{
  translation {x:.3f} {y:.3f} {TILE_Z}
  label "{label}"
  textureUrl ["{tex}"]
}}
"""
    children.importMFNodeFromString(-1, proto)

# ------------------------
# GENERATE FIELD
# ------------------------
for ix in range(COLS):
    for iy in range(ROWS):
        x = START_X + ix * TILE_SIZE
        y = START_Y + iy * TILE_SIZE

        r = random.random()
        if r < 0.60:
            label = "soil"
        elif r < 0.85:
            label = "crop"
        else:
            label = "weed"

        spawn_tile(x, y, label)

print("🌱 4×18 field generated")

# ------------------------
# TRACK TRACTOR TILE
# ------------------------
tractor = sup.getFromDef("TRACTOR")
t_field = tractor.getField("translation")

while sup.step(timestep) != -1:
    pos = t_field.getSFVec3f()
    tx = round((pos[0] - START_X) / TILE_SIZE)
    ty = round((pos[1] - START_Y) / TILE_SIZE)

    label = "unknown"

    for i in range(children.getCount()):
        node = children.getMFNode(i)
        if node.getTypeName() != "Solid":
            continue

        npos = node.getField("translation").getSFVec3f()
        if round(npos[0] - START_X, 2) == round(tx * TILE_SIZE, 2) and \
           round(npos[1] - START_Y, 2) == round(ty * TILE_SIZE, 2):
            label = node.getField("name").getSFString()
            break

    emitter.send(label.encode("utf-8"))
