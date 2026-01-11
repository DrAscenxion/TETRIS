# Імпортуємо бібліотеки
import pygame
import random

# Ініціалізуємо pygame
pygame.init()

# Розміри вікна гри
WIDTH, HEIGHT = 300, 600
# Розмір одного блока
BLOCK_SIZE = 30
# Кількість колонок і рядків
COLUMNS, ROWS = WIDTH // BLOCK_SIZE, HEIGHT // BLOCK_SIZE

# Створюємо вікно гри
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Тетріс")

# Створюємо годинник для FPS
clock = pygame.time.Clock()

# Фігури (їх форми у вигляді масиву)
SHAPES = {
    'S': [['.....',
           '.....',
           '..XX.',
           '.XX..',
           '.....'],
          ['.....',
           '..X..',
           '..XX.',
           '...X.',
           '.....']],
    'Z': [['.....',
           '.....',
           '.XX..',
           '..XX.',
           '.....'],
          ['.....',
           '..X..',
           '.XX..',
           '.X...',
           '.....']],
    'I': [['..X..',
           '..X..',
           '..X..',
           '..X..',
           '.....'],
          ['.....',
           'XXXX.',
           '.....',
           '.....',
           '.....']],
    'O': [['.....',
           '.....',
           '.XX..',
           '.XX..',
           '.....']],
    'J': [['.....',
           '.X...',
           '.XXX.',
           '.....',
           '.....'],
          ['.....',
           '..XX.',
           '..X..',
           '..X..',
           '.....'],
          ['.....',
           '.....',
           '.XXX.',
           '...X.',
           '.....'],
          ['.....',
           '..X..',
           '..X..',
           '.XX..',
           '.....']],
    'L': [['.....',
           '...X.',
           '.XXX.',
           '.....',
           '.....'],
          ['.....',
           '..X..',
           '..X..',
           '..XX.',
           '.....'],
          ['.....',
           '.....',
           '.XXX.',
           '.X...',
           '.....'],
          ['.....',
           '.XX..',
           '..X..',
           '..X..',
           '.....']],
    'T': [['.....',
           '..X..',
           '.XXX.',
           '.....',
           '.....'],
          ['.....',
           '..X..',
           '..XX.',
           '..X..',
           '.....'],
          ['.....',
           '.....',
           '.XXX.',
           '..X..',
           '.....'],
          ['.....',
           '..X..',
           '.XX..',
           '..X..',
           '.....']]
}

# Кольори для кожної фігури
COLORS = {
    'S': (0, 255, 0),
    'Z': (255, 0, 0),
    'I': (0, 255, 255),
    'O': (255, 255, 0),
    'J': (0, 0, 255),
    'L': (255, 165, 0),
    'T': (160, 0, 240)
}

# Клас для фігур
class Piece:
    def __init__(self, x, y, shape):
        self.x = x
        self.y = y
        self.shape = shape
        self.color = COLORS[shape]
        self.rotation = 0

    # Отримати вигляд фігури (у поточній ротації)
    def image(self):
        return SHAPES[self.shape][self.rotation % len(SHAPES[self.shape])]

    # Повертає координати всіх клітинок фігури
    def cells(self):
        positions = []
        for i, row in enumerate(self.image()):
            for j, val in enumerate(row):
                if val == 'X':
                    positions.append((self.x + j - 2, self.y + i - 2))
        return positions

# Створюємо ігрову сітку
def create_grid(locked={}):
    grid = [[(0, 0, 0) for _ in range(COLUMNS)] for _ in range(ROWS)]
    for y in range(ROWS):
        for x in range(COLUMNS):
            if (x, y) in locked:
                grid[y][x] = locked[(x, y)]
    return grid

# Перевіряє, чи фігура в межах поля
def valid_space(piece, grid):
    for x, y in piece.cells():
        if x < 0 or x >= COLUMNS or y >= ROWS or (y >= 0 and grid[y][x] != (0, 0, 0)):
            return False
    return True

# Видаляє заповнені рядки
def clear_rows(grid, locked):

    rows_cleared = 0
    for y in range(ROWS - 1, -1, -1):
            if (0, 0, 0) not in grid[y]:
                rows_cleared += 1
                for x in range(COLUMNS):
                    del locked[(x, y)]
                for key in sorted(locked.keys(), key=lambda k: k[1], reverse=True):
                    x, y1 = key
                    if y1 < y:
                        locked[(x, y1 + 1)] = locked.pop((x, y1))
    return rows_cleared

# Малює поле
def draw_grid(grid):
    for y in range(ROWS):
        for x in range(COLUMNS):
            pygame.draw.rect(screen, grid[y][x],
                             (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
    for x in range(COLUMNS):
        pygame.draw.line(screen, (128, 128, 128), (x * BLOCK_SIZE, 0), (x * BLOCK_SIZE, HEIGHT))
    for y in range(ROWS):
        pygame.draw.line(screen, (128, 128, 128), (0, y * BLOCK_SIZE), (WIDTH, y * BLOCK_SIZE))

# Відображає текст
def draw_text(text, size, color, surface, x, y):
    font = pygame.font.SysFont('Arial', size)
    label = font.render(text, True, color)
    surface.blit(label, (x, y))

# Основна функція гри
def main():
    locked = {}
    grid = create_grid(locked)
    current = Piece(5, 0, random.choice(list(SHAPES.keys())))
    next_piece = Piece(5, 0, random.choice(list(SHAPES.keys())))
    fall_time = 0
    fall_speed = 0.5
    score = 0
    running = True
    while running:
        grid = create_grid(locked)
        fall_time += clock.get_rawtime()
        clock.tick()

        # Автоматичне падіння фігури
        if fall_time / 1000 > fall_speed:
            current.y += 1
            if not valid_space(current, grid):
                current.y -= 1
                for x, y in current.cells():
                    locked[(x, y)] = current.color
                current = next_piece
                next_piece = Piece(5, 0, random.choice(list(SHAPES.keys())))
                score += clear_rows(grid, locked) * 100
            fall_time = 0

        # Обробка подій клавіатури
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    current.x -= 1
                    if not valid_space(current, grid):
                        current.x += 1
                if event.key == pygame.K_RIGHT:
                    current.x += 1
                    if not valid_space(current, grid):
                        current.x -= 1
                if event.key == pygame.K_DOWN:
                    current.y += 1
                    if not valid_space(current, grid):
                        current.y -= 1
                if event.key == pygame.K_F1:
                    current.rotation += 1
                    if not valid_space(current, grid):
                        current.rotation -= 1

        # Перевірка програшу
        if any(y < 1 for x, y in current.cells() if (x, y) in locked):
            draw_text("Гру завершено", 40, (255, 0, 0), screen, 50, HEIGHT // 2 - 50)
            pygame.display.update()
            pygame.time.delay(2000)
            running = False

        # Малюємо все
        screen.fill((0, 0, 0))
        draw_grid(grid)

        for x, y in current.cells():
            if y >= 0:
                pygame.draw.rect(screen, current.color,
                                 (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

        draw_text(f"Очки: {score}", 24, (255, 255, 255), screen, 10, 10)
        pygame.display.update()

    pygame.quit()

# Запускаємо гру
main()