import pygame
import random

pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 800
BACKGROUND_COLOR = (211, 211, 211)  # Light gray color
TILE_SIZE = 200
TILE_COLOR = (169, 169, 169)  # Dark gray color
TILE_OUTLINE_COLOR = (255, 255, 255)  # White color
TILE_VALUES = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0]
TILE_VALUE_COLOR = (0, 0, 0)  # Black color

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Slider Puzzle")


class Button:
    def __init__(
        self,
        surf,
        msg,
        coords,
        txt_color=(255, 255, 255),
        font="roboto.ttf",
    ):
        self.surf = surf
        self.msg = msg
        self.x, self.y = coords
        self.txt_color = txt_color
        self.font = font
        self.ft30 = pygame.freetype.Font(self.font, 30)
        self.ft34 = pygame.freetype.Font(self.font, 34)
        self.over = False
        self.button = self.ft30.render_to(
            self.surf,
            (self.x - 9 * len(self.msg), self.y - 21),
            self.msg,
            self.txt_color,
        )

    def update(self):
        if self.button.collidepoint(pygame.mouse.get_pos()):
            self.over = True
        else:
            self.over = False
        if self.over and pygame.mouse.get_pressed()[0]:
            return True

    def draw(self):
        if self.over:
            self.button = self.ft34.render_to(
                self.surf,
                (self.x - 10 * len(self.msg), self.y - 22.5),
                self.msg,
                self.txt_color,
            )
        else:
            self.button = self.ft30.render_to(
                self.surf,
                (self.x - 9 * len(self.msg), self.y - 21),
                self.msg,
                self.txt_color,
            )


class Tile:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.value = 0
        self.rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)

    def draw(self, screen):
        pygame.draw.rect(screen, TILE_COLOR, self.rect)  # Draw tile background
        if self.value != 0:
            font = pygame.font.Font(None, 74)
            text = font.render(str(self.value), True, TILE_VALUE_COLOR)
            text_rect = text.get_rect(center=self.rect.center)
            screen.blit(text, text_rect)


def is_solvable(tile_values):
    # Count inversions
    inv_count = 0
    for i in range(15):
        for j in range(i + 1, 16):
            if (
                tile_values[i] != 0
                and tile_values[j] != 0
                and tile_values[i] > tile_values[j]
            ):
                inv_count += 1
    # Find the row of the blank (0), counting from the bottom
    blank_index = tile_values.index(0)
    blank_row_from_bottom = 4 - (blank_index // 4)
    # For 4x4: if blank is on even row from bottom, inversions must be odd; if odd row, inversions must be even
    if blank_row_from_bottom % 2 == 0:
        return inv_count % 2 == 1
    else:
        return inv_count % 2 == 0


def check_win_condition():
    for i in range(len(tiles)):
        if tiles[i].value != TILE_VALUES[i]:
            return False
    return True


def find_empty_tile(tiles):
    for i in range(len(tiles)):
        if tiles[i].value == 0:
            return i
    return None


def move_tile(tiles, direction, zero_value):
    global number_of_moves
    x, y = tiles[zero_value].x, tiles[zero_value].y
    # Find the target index based on the direction
    target_index = None
    if direction == "up" and y < 3:
        target_index = zero_value + 4
    elif direction == "down" and y > 0:
        target_index = zero_value - 4
    elif direction == "left" and x < 3:
        target_index = zero_value + 1
    elif direction == "right" and x > 0:
        target_index = zero_value - 1
    if target_index is not None:
        number_of_moves += 1
        # Swap tile values
        tiles[zero_value].value, tiles[target_index].value = (
            tiles[target_index].value,
            tiles[zero_value].value,
        )


def draw_tiles(screen, tiles):
    screen.fill(BACKGROUND_COLOR)  # Fill the screen with light gray
    for i in range(len(tiles)):
        if tiles[i].value != 0:
            tiles[i].draw(screen)
        pygame.draw.rect(
            screen, TILE_OUTLINE_COLOR, tiles[i].rect, 2
        )  # Draw tile outline


def reset_game():
    global tiles, number_of_moves
    tiles = []
    number_of_moves = 0  # Reset number of moves
    while True:
        tile_values = TILE_VALUES[:]
        random.shuffle(tile_values)
        if is_solvable(tile_values):
            break
    screen.fill(BACKGROUND_COLOR)
    x = 0
    for i in range(screen.get_width() // TILE_SIZE):
        for j in range(screen.get_height() // TILE_SIZE):
            tiles.append(Tile(j, i))
            tiles[x].value = tile_values.pop(0)
            x += 1


def menu(screen, tiles):
    exit_button = Button(
        screen, "Exit", (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50), "darkblue"
    )
    reply_button = Button(
        screen, "Replay", (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100), "darkblue"
    )
    while True:
        screen.fill(BACKGROUND_COLOR)  # Fill the screen with light gray
        draw_tiles(screen, tiles)  # Draw the tiles
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

        number_of_moves_text = f"Number of Moves: {number_of_moves}"
        font = pygame.font.Font(None, 36)
        text = font.render(number_of_moves_text, True, "black")
        screen.blit(
            text, (SCREEN_WIDTH // 2 - text.get_width() // 2, SCREEN_HEIGHT // 2)
        )
        exit_button.draw()
        reply_button.draw()
        if exit_button.update():
            return False
        if reply_button.update():
            reset_game()
            return True
        pygame.display.update()  # Update the display


def main(screen):
    global tiles
    running = True
    reset_game()
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                return
            elif event.type == pygame.KEYDOWN:
                zero_value = find_empty_tile(tiles)
                if event.key == pygame.K_ESCAPE:
                    running = False
                    return
                elif event.key == pygame.K_UP:
                    move_tile(tiles, "up", zero_value)
                elif event.key == pygame.K_DOWN:
                    move_tile(tiles, "down", zero_value)
                elif event.key == pygame.K_LEFT:
                    move_tile(tiles, "left", zero_value)
                elif event.key == pygame.K_RIGHT:
                    move_tile(tiles, "right", zero_value)
        draw_tiles(screen, tiles)
        pygame.display.update()  # Update the display
        pygame.time.delay(100)
        pygame.display.flip()
        if check_win_condition():
            running = menu(screen, tiles)


if __name__ == "__main__":
    main(screen)
