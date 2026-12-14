
"""Flappy Dino: Race Against Extinction.

The player is a pterodactyl trying to escape an asteroid.
Use the up and down arrows to dodge lava rocks and asteroids.
Reach a distance of 1000 before the asteroid hits to win.
Each pair of rocks passed adds one point to the score.
Scores are saved and a random quote appears at the end.
Press R to restart.
"""

import random
import math
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import pygame
import requests

WIDTH, HEIGHT = 1000, 650

# Background colors
SKY = (245, 175, 125)
SUN = (255, 215, 130)
MOUNTAIN = (155, 115, 105)
VOLCANO = (95, 75, 70)
SMOKE = (145, 125, 120)
GRASS = (105, 125, 75)
DIRT = (110, 80, 55)

# Lava rock colors
ROCK = (65, 60, 60)
DARK_ROCK = (40, 35, 35)
LIGHT_ROCK = (95, 85, 80)
LAVA = (255, 100, 25)
LAVA_GLOW = (255, 195, 65)
LAVA_RED = (210, 45, 20)

# Dino colors
GREEN = (135, 185, 95)
DARK_GREEN = (65, 110, 55)
LIGHT_GREEN = (205, 225, 150)

WHITE = (255, 255, 255)
BLACK = (25, 25, 25)
CREAM = (255, 240, 210)
BROWN = (115, 80, 50)

# Game settings
DINO_X = 180
DINO_SPEED = 6
PIPE_WIDTH = 85
PIPE_GAP = 210
PIPE_SPACING = 350
PIPE_SPEED = 4

GROUND_HEIGHT = 45
GROUND_TOP = HEIGHT - GROUND_HEIGHT

# How far the player has to go to win
TARGET_DISTANCE = 1000

# The player has 60 seconds before impact.
IMPACT_TIME = 60

# Path keeps scores.txt in the same folder as this program.
SCORE_FILE = Path(__file__).with_name("scores.txt")
QUOTE_URL = "https://thequoteshub.com/api/"

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Dino: Race Against Extinction")
clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 24)
small_font = pygame.font.SysFont("Arial", 18)
big_font = pygame.font.SysFont("Arial", 48, bold=True)
title_font = pygame.font.SysFont("Arial", 58, bold=True)


@dataclass
class Dino:
    # The dataclass makes the init method for us.
    x: int = DINO_X
    y: float = HEIGHT // 2

    def move(self):
        keys = pygame.key.get_pressed()

        # In Pygame, smaller y values move the dino up.
        if keys[pygame.K_UP]:
            self.y -= DINO_SPEED

        if keys[pygame.K_DOWN]:
            self.y += DINO_SPEED

    def hitbox(self):
        # Invisible rectangle used for collision detection.
        # Slightly smaller than the drawing to make it more forgiving.
        return pygame.Rect(
            int(self.x - 25), int(self.y - 18), 65, 35
        )

    def draw(self):
        x = self.x
        y = int(self.y)

        # Sin makes the wings move up and down repeatedly.
        # get_ticks gives the time since Pygame started in ms.
        wing = int(math.sin(pygame.time.get_ticks() / 90) * 18)

        # Tail
        pygame.draw.polygon(
            screen, DARK_GREEN,
            [(x - 15, y),
             (x - 55, y - 10),
             (x - 30, y + 12)]
        )

        # Big wing
        wing_points = [
            (x - 5, y),
            (x - 45, y - 40 + wing),
            (x - 30, y + 5),
            (x - 45, y + 22),
            (x + 10, y + 10)
        ]

        pygame.draw.polygon(screen, DARK_GREEN, wing_points)
        pygame.draw.polygon(screen, BLACK, wing_points, 2)

        # Wing detail
        pygame.draw.line(
            screen, GREEN,
            (x - 5, y),
            (x - 45, y - 40 + wing), 3
        )

        # Main body
        pygame.draw.ellipse(
            screen, GREEN,
            (x - 25, y - 13, 50, 30)
        )

        pygame.draw.ellipse(
            screen, BLACK,
            (x - 25, y - 13, 50, 30), 2
        )

        # Belly
        pygame.draw.ellipse(
            screen, LIGHT_GREEN,
            (x - 15, y + 2, 30, 12)
        )

        # Head
        pygame.draw.circle(
            screen, GREEN, (x + 22, y - 10), 15
        )

        # Pointy part on its head
        pygame.draw.polygon(
            screen, DARK_GREEN,
            [(x + 8, y - 18),
             (x - 5, y - 38),
             (x + 30, y - 18)]
        )

        # Long pterodactyl beak
        pygame.draw.polygon(
            screen, GREEN,
            [(x + 28, y - 18),
             (x + 58, y - 7),
             (x + 28, y + 2)]
        )

        pygame.draw.line(
            screen, BLACK,
            (x + 29, y - 5),
            (x + 53, y - 7), 2
        )

        # Eye
        pygame.draw.circle(
            screen, WHITE, (x + 25, y - 14), 6
        )

        pygame.draw.circle(
            screen, BLACK, (x + 28, y - 14), 3
        )

        # Small feet
        pygame.draw.line(
            screen, DARK_GREEN,
            (x - 8, y + 12), (x - 14, y + 23), 3
        )

        pygame.draw.line(
            screen, DARK_GREEN,
            (x + 5, y + 12), (x, y + 23), 3
        )


@dataclass
class Rock:
    x: float
    gap_y: int
    passed: bool = False

    def move(self, speed):
        # Move rocks left instead of moving the dino right.
        self.x -= speed

    def rectangles(self):
        # gap_y is the middle of the opening.
        # Half the gap goes above it and half goes below it.
        top_height = self.gap_y - PIPE_GAP // 2
        bottom_y = self.gap_y + PIPE_GAP // 2

        top = pygame.Rect(
            int(self.x), 0, PIPE_WIDTH, top_height
        )

        bottom = pygame.Rect(
            int(self.x), bottom_y,
            PIPE_WIDTH, GROUND_TOP - bottom_y
        )

        return top, bottom

    def draw(self):
        top, bottom = self.rectangles()

        # Draw both rocks using the same function.
        draw_lava_rock(top)
        draw_lava_rock(bottom)

    def collided_with(self, dino):
        top, bottom = self.rectangles()

        # colliderect returns True if two rectangles overlap.
        return (
            dino.hitbox().colliderect(top)
            or dino.hitbox().colliderect(bottom)
        )


def draw_lava_rock(rect):
    # Dark rectangle is the base of the obstacle.
    pygame.draw.rect(screen, ROCK, rect)
    pygame.draw.rect(screen, DARK_ROCK, rect, 4)

    # Different colored sections to give the rock some depth.
    pygame.draw.rect(
        screen, LIGHT_ROCK,
        (rect.x + 8, rect.y, 12, rect.height)
    )

    # The clip keeps cracks from being drawn outside the rock.
    old_clip = screen.get_clip()
    screen.set_clip(rect)

    # Zigzag lava cracks going down the rock.
    for y in range(rect.top + 15, rect.bottom, 65):

        crack = [
            (rect.x + 25, y),
            (rect.x + 45, y + 18),
            (rect.x + 32, y + 32),
            (rect.x + 62, y + 52)
        ]

        # Thick orange line and thinner yellow line over it.
        pygame.draw.lines(
            screen, LAVA, False, crack, 7
        )

        pygame.draw.lines(
            screen, LAVA_GLOW, False, crack, 3
        )

        # Smaller cracks
        pygame.draw.line(
            screen, LAVA_RED,
            (rect.x + 45, y + 18),
            (rect.x + 72, y + 10), 3
        )

    # Restore the normal drawing area.
    screen.set_clip(old_clip)


@dataclass
class Asteroid:
    x: float
    y: float
    radius: int
    speed: float

    def move(self):
        # Moves diagonally down and to the left.
        self.x -= self.speed
        self.y += self.speed * 0.35

    def draw(self):
        x = int(self.x)
        y = int(self.y)
        r = self.radius

        # Orange fire trail behind the asteroid.
        pygame.draw.polygon(
            screen, LAVA_RED,
            [(x - r, y - r),
             (x + r * 4, y - r * 3),
             (x + r, y + r)]
        )

        pygame.draw.polygon(
            screen, LAVA,
            [(x, y - r),
             (x + r * 3, y - r * 2),
             (x + r, y + r)]
        )

        pygame.draw.polygon(
            screen, LAVA_GLOW,
            [(x, y),
             (x + r * 2, y - r),
             (x + r, y + r)]
        )

        # Main asteroid
        pygame.draw.circle(screen, ROCK, (x, y), r)
        pygame.draw.circle(screen, LAVA, (x, y), r, 3)

        # Smaller circles for craters
        pygame.draw.circle(
            screen, DARK_ROCK,
            (x - r // 3, y - r // 3),
            max(2, r // 4)
        )

        pygame.draw.circle(
            screen, LIGHT_ROCK,
            (x + r // 3, y + r // 4),
            max(2, r // 3)
        )

    def collided_with(self, dino):
        # Find the closest point on the dino's hitbox
        # to the center of the asteroid.
        box = dino.hitbox()

        closest_x = max(box.left, min(self.x, box.right))
        closest_y = max(box.top, min(self.y, box.bottom))

        # hypot calculates the distance between the two points.
        distance = math.hypot(
            self.x - closest_x,
            self.y - closest_y
        )

        # If the distance is smaller than the radius, they touch.
        return distance < self.radius

    def offscreen(self):
        # True if the asteroid has left the game window.
        return (
            self.x < -100
            or self.y > HEIGHT + 100
        )


def draw_volcano(x, y):
    # Small volcano in the background.
    pygame.draw.polygon(
        screen, VOLCANO,
        [(x - 95, y),
         (x - 20, y - 130),
         (x + 20, y - 130),
         (x + 95, y)]
    )

    # Lava coming out of the top.
    pygame.draw.polygon(
        screen, LAVA,
        [(x - 20, y - 130),
         (x + 20, y - 130),
         (x + 28, y - 95),
         (x + 8, y - 105),
         (x - 5, y - 85),
         (x - 30, y - 100)]
    )

    # Lava flowing down the side.
    pygame.draw.lines(
        screen, LAVA, False,
        [(x + 8, y - 105),
         (x + 20, y - 75),
         (x + 12, y - 45),
         (x + 40, y - 10)], 6
    )

    # Overlapping circles make the smoke.
    # Sin makes it move slightly instead of being completely still.
    movement = int(
        math.sin(pygame.time.get_ticks() / 500) * 8
    )

    pygame.draw.circle(
        screen, SMOKE, (x, y - 150), 15
    )

    pygame.draw.circle(
        screen, SMOKE,
        (x + 15 + movement, y - 175), 20
    )

    pygame.draw.circle(
        screen, SMOKE,
        (x + 35 + movement, y - 200), 24
    )


def draw_plant(x, y):
    # Little prehistoric plants on the ground.
    pygame.draw.line(
        screen, BROWN, (x, y), (x, y - 45), 6
    )

    pygame.draw.ellipse(
        screen, DARK_GREEN,
        (x - 35, y - 50, 40, 16)
    )

    pygame.draw.ellipse(
        screen, DARK_GREEN,
        (x, y - 50, 40, 16)
    )

    pygame.draw.ellipse(
        screen, GREEN,
        (x - 12, y - 65, 25, 35)
    )


def draw_big_asteroid(time_left):
    # Progress starts at 0 and goes towards 1.
    # The closer it is to 1, the closer the asteroid is.
    progress = 1 - time_left / IMPACT_TIME
    progress = max(0, min(1, progress))

    # The asteroid gets bigger and lower as time runs out.
    radius = int(20 + progress * 100)
    x = 800
    y = int(70 + progress * 300)

    # Fire trail
    pygame.draw.polygon(
        screen, LAVA_RED,
        [(x - radius, y),
         (x + radius * 2, y - radius * 3),
         (x + radius, y + radius)]
    )

    pygame.draw.polygon(
        screen, LAVA,
        [(x - radius // 2, y),
         (x + radius, y - radius * 2),
         (x + radius, y + radius)]
    )

    pygame.draw.circle(
        screen, DARK_ROCK, (x, y), radius
    )

    pygame.draw.circle(
        screen, LAVA, (x, y), radius, 4
    )

    # Craters
    pygame.draw.circle(
        screen, ROCK,
        (x - radius // 3, y - radius // 3),
        max(2, radius // 4)
    )

    pygame.draw.circle(
        screen, ROCK,
        (x + radius // 3, y + radius // 4),
        max(2, radius // 5)
    )


def draw_background(time_left):
    # The sky gets darker as the asteroid gets closer.
    progress = 1 - time_left / IMPACT_TIME
    progress = max(0, min(1, progress))

    sky_color = (
        int(245 - progress * 65),
        int(175 - progress * 100),
        int(125 - progress * 55)
    )

    # Clears the old frame so nothing leaves trails.
    screen.fill(sky_color)

    # Sun
    pygame.draw.circle(screen, SUN, (200, 130), 65)

    # Giant asteroid is just part of the background.
    # The smaller asteroids are the ones we collide with.
    draw_big_asteroid(time_left)

    # Mountains
    pygame.draw.polygon(
        screen, MOUNTAIN,
        [(0, GROUND_TOP),
         (150, 310),
         (330, GROUND_TOP)]
    )

    pygame.draw.polygon(
        screen, MOUNTAIN,
        [(600, GROUND_TOP),
         (780, 280),
         (1000, GROUND_TOP)]
    )

    # Small volcano between the mountains.
    draw_volcano(470, GROUND_TOP)

    # Ground and grass
    pygame.draw.rect(
        screen, DIRT,
        (0, GROUND_TOP, WIDTH, GROUND_HEIGHT)
    )

    pygame.draw.rect(
        screen, GRASS,
        (0, GROUND_TOP, WIDTH, 12)
    )

    # Repeats plants across the screen.
    for x in range(40, WIDTH, 160):
        draw_plant(x, GROUND_TOP)


def make_rocks():
    # Three pairs of rocks to start with.
    rocks = []

    for i in range(3):
        rocks.append(
            Rock(
                WIDTH + i * PIPE_SPACING,
                random.randint(180, 420)
            )
        )

    return rocks


def make_asteroid(distance):
    # Asteroids get faster the farther the player goes.
    speed = random.uniform(5, 8) + distance / 400

    return Asteroid(
        x=WIDTH + random.randint(30, 150),
        y=random.randint(70, 400),
        radius=random.randint(12, 23),
        speed=speed
    )


def save_score(score):
    # Gets the current date and time from the computer.
    current_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    # "a" means append instead of overwriting old scores.
    # Each game adds exactly one new line.
    with open(SCORE_FILE, "a", encoding="utf-8") as file:
        file.write(
            f"{current_time} - Score: {score}\n"
        )


def fetch_quote():
    try:
        # Requests sends an HTTP request to the Quotes API.
        # Timeout stops the game from waiting forever.
        response = requests.get(QUOTE_URL, timeout=5)

        response.raise_for_status()

        # JSON gets converted into Python data.
        data = response.json()

        if isinstance(data, list):
            data = data[0]

        # Some responses put the quote inside another dictionary.
        if isinstance(data.get("quote"), dict):
            data = data["quote"]

        quote = data.get("text") or data.get("quote")
        author = data.get("author", "Unknown")

        if not isinstance(quote, str):
            return "Quote unavailable. Try again next round!"

        return f'"{quote}" - {author}'

    except (
        requests.RequestException,
        ValueError,
        KeyError,
        IndexError,
        AttributeError
    ):
        # If the API fails, the rest of the game still works.
        return "Could not load a quote. Check your internet."


def draw_centered_text(text, text_font, color, y):
    # Render turns text into a surface we can draw.
    surface = text_font.render(text, True, color)

    # get_rect centers it instead of guessing the x position.
    rectangle = surface.get_rect(
        center=(WIDTH // 2, y)
    )

    screen.blit(surface, rectangle)


def draw_quote(quote):
    # Split the quote into words so long quotes fit.
    words = quote.split()
    line = ""
    y = 390

    for word in words:
        next_line = (line + " " + word).strip()

        # Checks the actual pixel width of the text.
        if small_font.size(next_line)[0] > WIDTH - 200 and line:
            draw_centered_text(
                line, small_font, BLACK, y
            )

            y += 25
            line = word

        else:
            line = next_line

    if line:
        draw_centered_text(
            line, small_font, BLACK, y
        )


def draw_hud(score, distance, time_left):
    # HUD is the information displayed during the game.
    pygame.draw.rect(
        screen, CREAM, (15, 15, 240, 105),
        border_radius=10
    )

    score_text = font.render(
        f"Score: {score}", True, BLACK
    )

    distance_text = font.render(
        f"Distance: {int(distance)}/1000",
        True, BLACK
    )

    timer_text = font.render(
        f"Impact: {math.ceil(time_left)}s",
        True, LAVA_RED
    )

    screen.blit(score_text, (25, 23))
    screen.blit(distance_text, (25, 55))
    screen.blit(timer_text, (25, 87))

    # Progress bar at the bottom.
    bar_x = 250
    bar_y = HEIGHT - 30
    bar_width = 500

    pygame.draw.rect(
        screen, DARK_ROCK,
        (bar_x, bar_y, bar_width, 18),
        border_radius=8
    )

    # Divide distance by the target to get a fraction.
    progress = min(distance / TARGET_DISTANCE, 1)
    filled_width = int(bar_width * progress)

    if filled_width > 0:
        pygame.draw.rect(
            screen, GREEN,
            (bar_x, bar_y, filled_width, 18),
            border_radius=8
        )

    draw_centered_text(
        "DISTANCE TO SAFETY",
        small_font, WHITE, HEIGHT - 41
    )

    controls = small_font.render(
        "UP / DOWN to fly",
        True, WHITE
    )

    screen.blit(controls, (10, HEIGHT - 25))


def draw_start_screen():
    draw_background(IMPACT_TIME)

    pygame.draw.rect(
        screen, CREAM,
        (100, 100, WIDTH - 200, 440),
        border_radius=20
    )

    pygame.draw.rect(
        screen, DARK_ROCK,
        (100, 100, WIDTH - 200, 440),
        4, border_radius=20
    )

    draw_centered_text(
        "FLAPPY DINO",
        title_font, DARK_GREEN, 165
    )

    draw_centered_text(
        "RACE AGAINST EXTINCTION",
        font, LAVA_RED, 220
    )

    draw_centered_text(
        "An asteroid is heading towards Earth!",
        font, BLACK, 285
    )

    draw_centered_text(
        "Dodge the lava rocks and falling asteroids.",
        small_font, BLACK, 325
    )

    draw_centered_text(
        "Travel 1000 units before impact to survive.",
        small_font, BLACK, 355
    )

    draw_centered_text(
        "Use the UP and DOWN arrows to fly.",
        small_font, BLACK, 405
    )

    draw_centered_text(
        "Press SPACE to start",
        font, DARK_GREEN, 485
    )


def draw_end_screen(score, distance, quote, won, reason):
    # Panel over the game screen.
    pygame.draw.rect(
        screen, CREAM,
        (75, 70, WIDTH - 150, 500),
        border_radius=20
    )

    pygame.draw.rect(
        screen, DARK_ROCK,
        (75, 70, WIDTH - 150, 500),
        4, border_radius=20
    )

    # Different messages depending on if the player won.
    if won:
        draw_centered_text(
            "YOU SURVIVED!",
            big_font, DARK_GREEN, 140
        )

        draw_centered_text(
            "You escaped extinction!",
            font, DARK_GREEN, 200
        )

    else:
        draw_centered_text(
            "YOU'RE EXTINCT!",
            big_font, LAVA_RED, 140
        )

        draw_centered_text(
            reason, font, BLACK, 200
        )

    draw_centered_text(
        f"Final score: {score}",
        font, BLACK, 260
    )

    draw_centered_text(
        f"Distance: {int(distance)}/1000",
        font, BLACK, 300
    )

    draw_centered_text(
        "A quote for your next adventure:",
        small_font, BLACK, 350
    )

    draw_quote(quote)

    draw_centered_text(
        "Press R to play again",
        font, DARK_GREEN, 540
    )


# Starting values
dino = Dino()
rocks = make_rocks()
asteroids = []

score = 0
distance = 0
time_left = IMPACT_TIME

quote = ""
reason = ""
won = False

# The different screens of the game.
# start = menu
# playing = actual game
# ended = either won or lost
game_state = "start"

asteroid_timer = 0
running = True

# Main game loop
while running:

    # tick returns milliseconds since the last frame.
    # Divide by 1000 to convert it into seconds.
    dt = min(clock.tick(60) / 1000, 0.1)

    for event in pygame.event.get():

        # Close the window.
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            start_pressed = (
                event.key == pygame.K_SPACE
                and game_state == "start"
            )

            restart_pressed = (
                event.key == pygame.K_r
                and game_state == "ended"
            )

            if start_pressed or restart_pressed:

                # Reset all the variables for a new round.
                dino = Dino()
                rocks = make_rocks()
                asteroids = []

                score = 0
                distance = 0
                time_left = IMPACT_TIME

                won = False
                quote = ""
                reason = ""

                asteroid_timer = 0
                game_state = "playing"

                # Ignore time spent on the menu or fetching a quote.
                clock.tick()
                dt = 0

    if not running:
        break

    if game_state == "playing":

        dino.move()

        # Timer goes down based on elapsed seconds.
        time_left = max(0, time_left - dt)

        # Adds about 22 distance units every second.
        # Takes around 45 seconds to reach 1000.
        distance = min(
            TARGET_DISTANCE,
            distance + 22 * dt
        )

        # Rocks get faster as the player gets farther.
        rock_speed = PIPE_SPEED + distance / 350

        for rock in rocks:
            rock.move(rock_speed)

            # Check if the dino touches a rock.
            if rock.collided_with(dino):
                game_state = "ended"
                reason = "You crashed into a lava rock!"

        # Hitting the ground or top also ends the game.
        if game_state == "playing":
            if dino.hitbox().top <= 0:
                game_state = "ended"
                reason = "You flew too high!"

            elif dino.hitbox().bottom >= GROUND_TOP:
                game_state = "ended"
                reason = "You crashed into the ground!"

        if game_state == "playing":

            # Keep track of time since the last asteroid.
            asteroid_timer += dt

            # Asteroids appear more often later in the game.
            spawn_delay = max(0.9, 3 - distance / 500)

            if asteroid_timer >= spawn_delay:
                asteroids.append(
                    make_asteroid(distance)
                )

                asteroid_timer = 0

            for asteroid in asteroids:
                asteroid.move()

                if asteroid.collided_with(dino):
                    game_state = "ended"
                    reason = "You were hit by an asteroid!"

            # List comprehension removes offscreen asteroids.
            # This keeps the list from growing forever.
            asteroids = [
                asteroid for asteroid in asteroids
                if not asteroid.offscreen()
            ]

        if game_state == "playing":

            # Count each pair of rocks only once.
            for rock in rocks:

                if (
                    not rock.passed
                    and rock.x + PIPE_WIDTH < dino.hitbox().left
                ):
                    score += 1
                    rock.passed = True

            # Reuse old rocks when they go offscreen.
            for rock in rocks:

                if rock.x + PIPE_WIDTH < 0:

                    # Find the rock farthest to the right.
                    farthest = max(r.x for r in rocks)

                    rock.x = farthest + PIPE_SPACING

                    # Randomize where the next opening is.
                    rock.gap_y = random.randint(180, 420)

                    # Reset passed so the player can score again.
                    rock.passed = False

            # Check if the giant asteroid has hit.
            if time_left <= 0:
                game_state = "ended"
                reason = "The giant asteroid hit Earth!"

            # Check if the player reached safety.
            elif distance >= TARGET_DISTANCE:
                won = True
                game_state = "ended"

        # Only runs once when the game first ends.
        # Otherwise scores would save every frame.
        if game_state == "ended":
            save_score(score)
            quote = fetch_quote()

    # Drawing the screens
    if game_state == "start":
        draw_start_screen()

    else:
        draw_background(time_left)

        for rock in rocks:
            rock.draw()

        for asteroid in asteroids:
            asteroid.draw()

        dino.draw()

        draw_hud(score, distance, time_left)

        if game_state == "ended":
            draw_end_screen(
                score, distance, quote, won, reason
            )

    # Displays the finished frame.
    pygame.display.flip()

pygame.quit()
