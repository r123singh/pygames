import pygame
import random

# Initialize pygame
pygame.init()

# Set up display
WIDTH, HEIGHT = 800, 600
CELL_SIZE = 20
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

# Colors
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLACK = (0, 0, 0)

# Snake initial settings
snake = [pygame.Rect(100, 100, CELL_SIZE, CELL_SIZE)]
snake_dir = pygame.K_RIGHT

# Food initial settings
def random_food():
    return pygame.Rect(
        random.randrange(0, WIDTH, CELL_SIZE),
        random.randrange(0, HEIGHT, CELL_SIZE),
        CELL_SIZE, CELL_SIZE
    )

food = random_food()

clock = pygame.time.Clock()
running = True

while running:
    clock.tick(5)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key in [pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT]:
                # Prevent snake from reversing
                if (event.key == pygame.K_UP and snake_dir != pygame.K_DOWN) or \
                   (event.key == pygame.K_DOWN and snake_dir != pygame.K_UP) or \
                   (event.key == pygame.K_LEFT and snake_dir != pygame.K_RIGHT) or \
                   (event.key == pygame.K_RIGHT and snake_dir != pygame.K_LEFT):
                    snake_dir = event.key

    # Move snake
    head = snake[0].copy()
    if snake_dir == pygame.K_UP:
        head.y -= CELL_SIZE
    elif snake_dir == pygame.K_DOWN:
        head.y += CELL_SIZE
    elif snake_dir == pygame.K_LEFT:
        head.x -= CELL_SIZE
    elif snake_dir == pygame.K_RIGHT:
        head.x += CELL_SIZE

    # Check for collisions with walls
    if head.x < 0 or head.x >= WIDTH or head.y < 0 or head.y >= HEIGHT:
        running = False

    # Check for collisions with self
    if head.collidelist(snake) != -1:
        running = False

    # Add new head to snake
    snake.insert(0, head)

    # Check for food collision
    if head.colliderect(food):
        food = random_food()
    else:
        snake.pop()  # Remove tail if not eating

    # Draw everything
    screen.fill(BLACK)
    pygame.draw.rect(screen, RED, food)
    for segment in snake:
        pygame.draw.rect(screen, GREEN, segment)
    pygame.display.flip()

pygame.quit()