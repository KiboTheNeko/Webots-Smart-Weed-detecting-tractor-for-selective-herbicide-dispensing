from controller import Robot

def run_robot():
    robot = Robot()
    timestep = int(robot.getBasicTimeStep())
    
    # --- Device Setup ---
    cam = robot.getDevice("cam")
    cam.enable(timestep)
    
    pen = robot.getDevice("pen")
    
    # Drive Motors
    wheel_names = ["flm", "blm", "frm", "brm"]
    wheels = [robot.getDevice(name) for name in wheel_names]
    for motor in wheels:
        if motor:
            motor.setPosition(float('inf'))
            motor.setVelocity(0.0)

    # --- Calibration Parameters ---
    SPEED = -2.0  
    RED_SENSITIVITY = 150 
    
    while robot.step(timestep) != -1:
        for motor in wheels:
            motor.setVelocity(SPEED)

        image = cam.getImage()
        width = cam.getWidth()
        height = cam.getHeight()
        
        # Reset the detection flag every single frame
        weed_in_strike_zone = False
        
        # --- DETECTION ZONE ---
        # Looking at a narrow strip (70% down to 80% down the image)
        scan_y_start = int(height * 0.70)
        scan_y_end = int(height * 0.80)
        scan_x_start = int(width * 0.25)
        scan_x_end = int(width * 0.75)

        for x in range(scan_x_start, scan_x_end, 4):
            for y in range(scan_y_start, scan_y_end, 4):
                r = cam.imageGetRed(image, width, x, y)
                g = cam.imageGetGreen(image, width, x, y)
                b = cam.imageGetBlue(image, width, x, y)
                
                # If Red is significantly higher than Green and Blue
                if r > RED_SENSITIVITY and r > (g + 50) and r > (b + 50):
                    weed_in_strike_zone = True
                    break
            if weed_in_strike_zone:
                break

        # --- TOGGLE LOGIC ---
        if weed_in_strike_zone:
            pen.write(True)
            print("NOZZLE: ON")
        else:
            # This is now guaranteed to run if weed_in_strike_zone is False
            pen.write(False)

if __name__ == "__main__":
    run_robot()