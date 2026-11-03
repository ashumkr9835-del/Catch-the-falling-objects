import argparse
import random
import sys
import unittest
from dataclasses import dataclass

WIDTH, HEIGHT = 500, 600
BASKET_W, BASKET_H, BASKET_Y = 80, 20, 560
OBJECT_SIZE = 20
BASKET_SPEED, OBJECT_SPEED = 10, 5
STARTING_LIVES = 3
FPS = 60


@dataclass
class GameState:
    basket_x: int = 210
    score: int = 0
    lives: int = STARTING_LIVES
    object_x: int = 230
    object_y: int = 545
    game_over: bool = False


def move_basket(x, direction):
    """Move the basket 10 pixels left or right and clamp it to the window edges."""
    if direction == "LEFT":
        x -= BASKET_SPEED
    elif direction == "RIGHT":
        x += BASKET_SPEED
    return max(0, min(WIDTH - BASKET_W, x))


def overlaps(basket_x, basket_y, object_x, object_y):
    """Return whether the basket rectangle intersects the falling-object rectangle."""
    return (
        basket_x < object_x + OBJECT_SIZE
        and basket_x + BASKET_W > object_x
        and basket_y < object_y + OBJECT_SIZE
        and basket_y + BASKET_H > object_y
    )


def update_object(state):
    """Update the falling object, score, and lives; return the resulting game outcome."""
    if state.game_over:
        return "game_over"

    if overlaps(state.basket_x, BASKET_Y, state.object_x, state.object_y):
        state.score += 1
        return "caught"

    state.object_y += OBJECT_SPEED
    if state.object_y >= HEIGHT:
        state.lives = max(0, state.lives - 1)
        if state.lives == 0:
            state.game_over = True
        return "missed"
    return "falling"


def run_self_tests():
    """Test catching, movement limits and steps, invalid directions, misses, and game over."""
    class AssignmentTests(unittest.TestCase):
        def test_case_1_normal_catch(self):
            """Verify that catching an object adds one point without losing a life."""
            s = GameState(basket_x=210, object_x=230, object_y=545)
            self.assertEqual(update_object(s), "caught")
            self.assertEqual((s.score, s.lives), (1, 3))

        def test_case_2_boundaries(self):
            """Verify that moving beyond either edge keeps the basket in the window."""
            self.assertEqual(move_basket(0, "LEFT"), 0)
            self.assertEqual(move_basket(420, "RIGHT"), 420)

        def test_case_3_movement_step(self):
            """Verify that each frame of held movement advances the basket by 10 pixels."""
            self.assertEqual(move_basket(100, "LEFT"), 90)
            self.assertEqual(move_basket(100, "RIGHT"), 110)

        def test_case_4_invalid_key(self):
            """Verify that an unsupported direction leaves the basket in place."""
            self.assertEqual(move_basket(210, "UP"), 210)

        def test_case_5_miss_and_game_over(self):
            """Verify that misses reduce lives and the last miss ends the game."""
            s = GameState(basket_x=210, object_x=400, object_y=600)
            self.assertEqual(update_object(s), "missed")
            self.assertEqual((s.lives, s.score), (2, 0))

            s = GameState(basket_x=210, object_x=400, object_y=600,
                          lives=1, score=7)
            self.assertEqual(update_object(s), "missed")
            self.assertEqual((s.lives, s.score, s.game_over), (0, 7, True))

    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(AssignmentTests)
    )
    return result.wasSuccessful()


def run_game():
    """Create the Pygame window and run input, game updates, and drawing until exit."""
    try:
        import pygame
    except ImportError:
        print("Pygame is required. Install it using: python3 -m pip install pygame")
        return 1

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Catch the Falling Objects")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 32)
    big_font = pygame.font.Font(None, 58)

    state = GameState(
        basket_x=(WIDTH - BASKET_W) // 2,
        object_x=random.randint(0, WIDTH - OBJECT_SIZE),
        object_y=0
    )
    running = True

    while running:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        if not state.game_over:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] and not keys[pygame.K_RIGHT]:
                state.basket_x = move_basket(state.basket_x, "LEFT")
            elif keys[pygame.K_RIGHT] and not keys[pygame.K_LEFT]:
                state.basket_x = move_basket(state.basket_x, "RIGHT")

        if not state.game_over:
            outcome = update_object(state)
            if outcome in ("caught", "missed"):
                state.object_x = random.randint(0, WIDTH - OBJECT_SIZE)
                state.object_y = 0

        screen.fill((245, 247, 250))
        pygame.draw.rect(
            screen, (35, 105, 190),
            (state.basket_x, BASKET_Y, BASKET_W, BASKET_H),
            border_radius=5
        )
        if not state.game_over:
            pygame.draw.rect(
                screen, (235, 95, 65),
                (state.object_x, state.object_y, OBJECT_SIZE, OBJECT_SIZE),
                border_radius=4
            )

        screen.blit(font.render(f"Score: {state.score}", True, (25, 30, 40)), (15, 15))
        screen.blit(
            font.render(f"Lives: {state.lives}", True, (25, 30, 40)),
            (WIDTH - 115, 15)
        )

        if state.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((255, 255, 255, 210))
            screen.blit(overlay, (0, 0))
            title = big_font.render("GAME OVER", True, (180, 35, 35))
            final = font.render(f"Final Score: {state.score}", True, (25, 30, 40))
            hint = font.render("Close the window to exit", True, (25, 30, 40))
            screen.blit(title, title.get_rect(center=(WIDTH // 2, 250)))
            screen.blit(final, final.get_rect(center=(WIDTH // 2, 310)))
            screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 355)))

        pygame.display.flip()

    pygame.quit()
    return 0


def main():
    """Parse command-line arguments and run either the game or its self-tests."""
    parser = argparse.ArgumentParser(description="Catch falling objects.")
    parser.add_argument("--self-test", action="store_true",
                        help="run the deterministic assignment tests")
    args = parser.parse_args()
    if args.self_test:
        return 0 if run_self_tests() else 1
    return run_game()


if __name__ == "__main__":
    sys.exit(main())
