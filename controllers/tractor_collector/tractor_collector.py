from controller import Robot, Keyboard
import os

# ------------------------
# INIT
# ------------------------
robot = Robot()
timestep = int(robot.getBasicTimeStep())

keyboard = Keyboard()
keyboard.enable(timestep)

# ------------------------
# DEVICES
# ------------------------
cam = robot.getDevice("cam")
cam.enable(timestep)

receiver = robot.getDevice("receiver")
receiver.setChannel(1)
receiver.enable(timestep)

left_motors = [robot.getDevice("flm"), robot.getDevice("blm")]
right_motors = [robot.getDevice("frm"), robot.getDevice("brm")]

for m in left_motors + right_motors:
    m.setPosition(float("inf"))
    m.setVelocity(0.0)

# ------------------------
# DATASET PATH (FIXED)
# ------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "..", "..", "dataset")
os.makedirs(DATASET_DIR, exist_ok=True)

SAVE_INTERVAL = 0.5  # seconds
last_save_time = 0.0

print("🚜 Tractor ready — dataset recording active")

# ------------------------
# MOTOR CONTROL
# ------------------------
def set_speed(left, right):
    for m in left_motors:
        m.setVelocity(left)
    for m in right_motors:
        m.setVelocity(right)

# ------------------------
# MAIN LOOP
# ------------------------
while robot.step(timestep) != -1:
    key = keyboard.getKey()
    speed = 4.0

    if key == Keyboard.UP:
        set_speed(speed, speed)
    elif key == Keyboard.DOWN:
        set_speed(-speed, -speed)
    elif key == Keyboard.LEFT:
        set_speed(-speed, speed)
    elif key == Keyboard.RIGHT:
        set_speed(speed, -speed)
    else:
        set_speed(0, 0)

    # ------------------------
    # RECEIVE LABEL
    # ------------------------
    label = None
    if receiver.getQueueLength() > 0:
        label = receiver.getString()
        receiver.nextPacket()

    # ------------------------
    # SAVE IMAGE
    # ------------------------
    if label in ["soil", "crop", "weed"]:
        now = robot.getTime()
        if now - last_save_time >= SAVE_INTERVAL:
            last_save_time = now

            label_dir = os.path.join(DATASET_DIR, label)
            os.makedirs(label_dir, exist_ok=True)

            filename = f"{label}_{int(now * 100)}.png"
            cam.saveImage(os.path.join(label_dir, filename), 100)

            print(f"📸 Saved {label}/{filename}")
