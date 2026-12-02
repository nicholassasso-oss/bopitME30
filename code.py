# Write your code here :-)
import time
import random
from adafruit_circuitplayground import cp

time_limit = 5.0
score = 0
##Vuon's Contribution

def update_score(correct, reaction_time):
    global score

    if correct:
        score += 1
        cp.pixels.fill((0, 255, 0))

        print("Reaction Time:", reaction_time, "seconds")
        print("Current Score:", score)

    else:
        cp.pixels.fill((255, 0, 0))

        print("Game Over")
        print("Final Score:", score)

##Nick's Contribution
# Shake sensitivity:
# Lower number = easier to trigger, if it was set to low, it would go off by just holding it.
SHAKE_THRESHOLD = 20

cp.pixels.fill((0, 0, 0))
# Calibrate the light sensor when the program begins.
# Keep the light sensor uncovered during startup and in a fairly lit room, if its too dark then the sensor cant calibrate correctly at the start. 
print("Keep the light sensor uncovered...")
time.sleep(2)

light_total = 0

for reading in range(20):
    light_total = light_total + cp.light
    time.sleep(0.05)

normal_light = light_total / 20

# Cover It is detected when the light falls below 35% of the normal uncovered light level, this requires a simple hand going over the sensor rather than having to mash your entire hand into the sensor to make it dark.
COVER_THRESHOLD = normal_light * 0.35

print("Normal light level:", normal_light)
print("Cover threshold:", COVER_THRESHOLD)
print("Module 2 is ready.")


def detect_player_action():
    """Check the CPX inputs and return the detected action."""

    # Button A represents Bop It
    if cp.button_a:
        return "bop"

    # Button B represents Press It
    elif cp.button_b:
        return "press"

    # Accelerometer represents Shake It
    elif cp.shake(shake_threshold=SHAKE_THRESHOLD):
        return "shake"

    # Light sensor represents Cover It
    elif cp.light < COVER_THRESHOLD:
        return "cover"

    # No action has been detected
    else:
        return None


def wait_for_release(action):
    """Prevent one action from being counted multiple times."""

    if action == "bop":
        while cp.button_a:
            time.sleep(0.01)

    elif action == "press":
        while cp.button_b:
            time.sleep(0.01)

    elif action == "cover":
        while cp.light < COVER_THRESHOLD:
            time.sleep(0.01)


def check_player_action(current_command, time_limit=3.0):
    """
    Wait for the player to respond.

    Returns:
        correct        - True or False
        player_action  - Action detected or 'No Response'
        reaction_time  - Response time in seconds
    """

    starting_time = time.monotonic()

    while time.monotonic() - starting_time < time_limit:

        player_action = detect_player_action()

        if player_action is not None:
            reaction_time = time.monotonic() - starting_time

            if reaction_time >= time_limit:
                return False, "No Response", time_limit

            correct = player_action == current_command

            return correct, player_action, reaction_time

        time.sleep(0.01)

    # Nothing was detected before the time limit
    print("Command:", current_command)
    print("Player action: No Response")
    print("Correct: False")

    return False, "No Response", time_limit

##Louis' Contribution
commands = ["shake", "bop", "cover", "press"]
command_sounds = {
    "shake": "Shake it.wav",
    "bop": "Bop it.wav",
    "cover": "Cover it.wav",
    "press": "Press it.wav"
}

def play_command(command):
    filename = command_sounds[command]
    cp.play_file(filename)

#GAME INITIALIZATION
print("Press Button A to start!")

# Wait for Button A to be pressed.
while not cp.button_a:
    time.sleep(0.01)

# Wait for release so the start press isn't counted as Bop It.
while cp.button_a:
    time.sleep(0.01)

#MAIN GAME LOOP
while True:
    cp.pixels.fill((0, 0, 0))

    # Louis: select and announce the command.
    current_command = random.choice(commands)
    play_command(current_command)

    # Nick: time and evaluate the response.
    correct, player_action, reaction_time = check_player_action(
        current_command, time_limit
    )

    # Vuon: update the score and show feedback.
    update_score(correct, reaction_time)

    if not correct:
        break

    time.sleep(0.3)              # Show green feedback
    cp.pixels.fill((0, 0, 0))    # Turn LEDs off before checking light
    time.sleep(0.05)             # Allow the sensor to settle

    wait_for_release(player_action)
    time.sleep(0.1)
