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

## Nick's Contribution
# I believe my contribution deserves a 95 out of 100 because I successfully developed a complete and reusable player-input system for four different CPX inputs. My code detects both buttons, accelerometer movement, and light-sensor coverage; calibrates the light sensor for the surrounding environment; measures reaction time; handles timeouts; compares the detected action with the current command; and prevents held inputs from being counted repeatedly. I also organized the program into separate functions so that my module could connect cleanly with the game-control and scoring modules. I did not use classes, which would have made the module more object-oriented and potentially easier to expand, so I believe a small deduction is fair.

# This value controls how much movement is required to detect "Shake It."
# A lower number makes the accelerometer more sensitive.
# If the number is too low, normal movement may accidentally trigger a shake.
SHAKE_THRESHOLD = 20


# Turn off all CPX NeoPixel lights before detecting player input.
# This gives the device a clear starting state.
cp.pixels.fill((0, 0, 0))


# Calibrate the light sensor when the program begins.
# Keep the light sensor uncovered during startup and in a fairly lit room.
# If the room is too dark, the sensor may not calibrate correctly.
print("Keep the light sensor uncovered...")

# Give the player two seconds to uncover the sensor before calibration starts.
time.sleep(2)


# This variable stores the total of all light sensor readings.
light_total = 0


# Take 20 light readings to determine the room's normal light level.
# Multiple readings are more dependable than using only one reading.
for reading in range(20):

    # Add the current light reading to the running total.
    light_total = light_total + cp.light

    # Wait briefly between readings.
    time.sleep(0.05)


# Calculate the average uncovered light level.
normal_light = light_total / 20


# "Cover It" is detected when the light falls below 35% of the normal
# uncovered light level.
#
# Using a percentage allows the program to adjust to different rooms
# instead of depending on one fixed light value.
#
# The value 35% was selected so that placing a hand over the sensor
# triggers the action without requiring the sensor to become completely dark.
COVER_THRESHOLD = normal_light * 0.35


# Display the calibration information in the serial console.
# These values are useful when testing or adjusting the sensor.
print("Normal light level:", normal_light)
print("Cover threshold:", COVER_THRESHOLD)
print("Module 2 is ready.")



def detect_player_action():
    """Check the CPX inputs and return the detected action."""

    # Button A represents Bop It.
    # If Button A is being pressed, return the word "bop."
    if cp.button_a:
        return "bop"

    # Button B represents Press It.
    # This condition is checked only when Button A is not pressed.
    elif cp.button_b:
        return "press"

    # The CPX accelerometer represents Shake It.
    # SHAKE_THRESHOLD controls the amount of movement needed.
    elif cp.shake(shake_threshold=SHAKE_THRESHOLD):
        return "shake"

    # The light sensor represents Cover It.
    # If the current light level is below the calibrated threshold,
    # the program determines that the player covered the sensor.
    elif cp.light < COVER_THRESHOLD:
        return "cover"

    # Return None when the player has not performed an action.
    # This allows the rest of the program to continue waiting.
    else:
        return None



def wait_for_release(action):
    """Prevent one action from being counted multiple times."""

    # If the player pressed Button A, wait until it is released.
    # This prevents one long button press from being counted repeatedly.
    if action == "bop":
        while cp.button_a:
            time.sleep(0.01)

    # If the player pressed Button B, wait until it is released.
    elif action == "press":
        while cp.button_b:
            time.sleep(0.01)

    # If the player covered the light sensor, wait until it is uncovered.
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

    # Record the exact time when the command begins.
    # time.monotonic() is useful for measuring elapsed time.
    starting_time = time.monotonic()

    # Continue checking for an action until the time limit is reached.
    while time.monotonic() - starting_time < time_limit:

        # Call the input-detection function to check all CPX inputs.
        player_action = detect_player_action()

        # Continue only when an actual player action was detected.
        if player_action is not None:

            # Calculate how many seconds the player took to respond.
            reaction_time = time.monotonic() - starting_time

            # Treat the action as no response if it occurred after
            # the allowed time limit.
            if reaction_time >= time_limit:
                return False, "No Response", time_limit

            # Compare the detected action with the current game command.
            # The result will be True if they match and False if they do not.
            correct = player_action == current_command

            # Return all three results to the main game controller.
            return correct, player_action, reaction_time

        # Pause briefly before checking the inputs again.
        # This avoids making the loop run unnecessarily fast.
        time.sleep(0.01)

    # This section runs when no action is detected before time expires.
    print("Command:", current_command)
    print("Player action: No Response")
    print("Correct: False")

    # Return a failed result, the no-response message, and the full time limit.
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
