import pygame
import random
import sys

# Initialize Pygame
pygame.init()
pygame.font.init()  # Initialize the font module

# --- Game Constants ---
SCREEN_WIDTH = 288
SCREEN_HEIGHT = 512
FPS = 60

# --- Colors (R, G, B) ---
COLOR_BACKGROUND = (135, 206, 235)  # Sky Blue
COLOR_BIRD = (255, 255, 0)         # Yellow
COLOR_PIPE = (0, 128, 0)          # Green
COLOR_FLOOR = (210, 180, 140)     # Tan/Brown
COLOR_TEXT = (255, 255, 255)      # White
COLOR_GAMEOVER = (220, 20, 60)    # Crimson Red

# --- Game Variables ---
GRAVITY = 0.25
BIRD_JUMP = -6
PIPE_SPEED = 3
PIPE_GAP = 150
PIPE_WIDTH = 70
PIPE_FREQUENCY = 1500  # Milliseconds
FLOOR_HEIGHT = 100

# --- Setup Game Window ---
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flappy Bird")
clock = pygame.time.Clock()

# --- Font ---
try:
    score_font = pygame.font.SysFont("Arial", 40, bold=True)
    game_over_font = pygame.font.SysFont("Arial", 50, bold=True)
    restart_font = pygame.font.SysFont("Arial", 25)
except:
    print("System font 'Arial' not found. Using default font.")
    score_font = pygame.font.Font(None, 50)
    game_over_font = pygame.font.Font(None, 64)
    restart_font = pygame.font.Font(None, 32)


# --- Game Functions ---

def draw_floor():
    """Draws the floor on the screen."""
    pygame.draw.rect(screen, COLOR_FLOOR, (0, SCREEN_HEIGHT - FLOOR_HEIGHT, SCREEN_WIDTH, FLOOR_HEIGHT))

def create_bird():
    """Creates and returns the bird's rectangle at the starting position."""
    # Using a 34x24 rect, similar to original sprite size
    return pygame.Rect(60, SCREEN_HEIGHT // 2 - 50, 34, 24)

def draw_bird(bird):
    """Draws the bird rectangle on the screen."""
    pygame.draw.rect(screen, COLOR_BIRD, bird)

def create_pipe():
    """Creates a new pair of pipe rectangles (top and bottom) at a random height."""
    random_pipe_pos = random.randint(SCREEN_HEIGHT // 2 - 100, SCREEN_HEIGHT // 2 + 100)
    
    # Bottom pipe
    bottom_pipe = pygame.Rect(SCREEN_WIDTH + 10, random_pipe_pos + PIPE_GAP // 2, PIPE_WIDTH, SCREEN_HEIGHT)
    
    # Top pipe
    top_pipe = pygame.Rect(SCREEN_WIDTH + 10, random_pipe_pos - PIPE_GAP // 2 - SCREEN_HEIGHT, PIPE_WIDTH, SCREEN_HEIGHT)
    
    return bottom_pipe, top_pipe

def move_pipes(pipes):
    """Moves all pipes to the left and returns the updated list."""
    new_pipes = []
    for pipe in pipes:
        pipe_rect = pipe['rect'].move(-PIPE_SPEED, 0)
        new_pipes.append({'rect': pipe_rect, 'passed': pipe['passed']})
    
    # Filter out pipes that are off-screen
    visible_pipes = [pipe for pipe in new_pipes if pipe['rect'].right > -50]
    return visible_pipes

def draw_pipes(pipes):
    """Draws all pipes on the screen."""
    for pipe in pipes:
        pygame.draw.rect(screen, COLOR_PIPE, pipe['rect'])

def check_collision(bird, pipes):
    """Checks for collisions between the bird, pipes, floor, and sky."""
    # Check for pipe collisions
    for pipe in pipes:
        if bird.colliderect(pipe['rect']):
            return True
            
    # Check for floor collision
    if bird.bottom >= SCREEN_HEIGHT - FLOOR_HEIGHT:
        return True
        
    # Check for sky collision
    if bird.top <= 0:
        return True
        
    return False

def update_score(pipes, bird, score):
    """Updates and returns the score if the bird passes a pipe."""
    for pipe in pipes:
        # Check if pipe center has passed the bird's center and it hasn't been scored yet
        if not pipe['passed'] and pipe['rect'].centerx < bird.centerx:
            pipe['passed'] = True  # Mark as passed
            score += 1
    return score

def draw_score(score, game_active):
    """Draws the current score on the screen."""
    if game_active:
        score_text = score_font.render(str(score), True, COLOR_TEXT)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 50))
        
        # Draw a small stroke for better visibility
        stroke_text = score_font.render(str(score), True, (0,0,0))
        screen.blit(stroke_text, score_rect.move(2, 2))
        screen.blit(stroke_text, score_rect.move(-2, -2))
        screen.blit(stroke_text, score_rect.move(2, -2))
        screen.blit(stroke_text, score_rect.move(-2, 2))
        
        screen.blit(score_text, score_rect)
    else:
        # Show final score on game over
        score_text = score_font.render(f"Score: {score}", True, COLOR_TEXT)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
        screen.blit(score_text, score_rect)

def game_over_screen(score):
    """Displays the game over message and the final score."""
    game_over_text = game_over_font.render("GAME OVER", True, COLOR_GAMEOVER)
    game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
    screen.blit(game_over_text, game_over_rect)

    restart_text = restart_font.render("Press SPACE to Restart", True, COLOR_TEXT)
    restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
    screen.blit(restart_text, restart_rect)
    
    draw_score(score, game_active=False)

def main_game_loop():
    """The main game loop."""
    
    # --- Initialize Game State ---
    bird_movement = 0
    bird = create_bird()
    pipe_list = []
    score = 0
    game_active = True
    
    # Timer for spawning pipes
    SPAWNPIPE = pygame.USEREVENT
    pygame.time.set_timer(SPAWNPIPE, PIPE_FREQUENCY)

    running = True
    while running:
        # --- Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.KEYDOWN:
                if (event.key == pygame.K_SPACE or event.key == pygame.K_UP):
                    if game_active:
                        bird_movement = 0  # Reset movement
                        bird_movement += BIRD_JUMP
                    else:
                        # Restart the game
                        game_active = True
                        pipe_list.clear()
                        bird = create_bird()
                        bird_movement = 0
                        score = 0
                        
            if event.type == SPAWNPIPE and game_active:
                bottom_pipe, top_pipe = create_pipe()
                pipe_list.append({'rect': bottom_pipe, 'passed': False})
                pipe_list.append({'rect': top_pipe, 'passed': False})

        # --- Game Logic ---
        if game_active:
            # Bird movement
            bird_movement += GRAVITY
            bird.y += bird_movement
            
            # Pipe movement
            pipe_list = move_pipes(pipe_list)
            
            # Collision check
            if check_collision(bird, pipe_list):
                game_active = False
                
            # Score update
            score = update_score(pipe_list, bird, score)

        # --- Drawing ---
        # Background
        screen.fill(COLOR_BACKGROUND)
        
        if game_active:
            # Draw game elements
            draw_pipes(pipe_list)
            draw_bird(bird)
            draw_score(score, game_active=True)
        else:
            # Draw game over screen
            game_over_screen(score)
        
        # Always draw the floor on top
        draw_floor()

        # --- Update Display ---
        pygame.display.update()
        
        # --- Frame Rate ---
        clock.tick(FPS)

# --- Start the Game ---
if __name__ == "__main__":
    main_game_loop()
