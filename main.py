import pygame
import random
import sys

# --- CONFIGURATION ---
WIDTH, HEIGHT = 450, 800
FPS = 60

# Colors (Nord/Cyberpunk Mix)
COLOR_BG = (20, 24, 35)       # Deep Navy
COLOR_PIPE = (46, 204, 113)   # Emerald Green
COLOR_PIPE_BORDER = (39, 174, 96)
COLOR_TEXT = (255, 255, 255)

# Bird Palette
BIRD_BODY = (255, 200, 0)     # Golden Yellow
BIRD_BEAK = (255, 80, 0)      # Orange/Red
BIRD_EYE = (255, 255, 255)    # White
BIRD_PUPIL = (0, 0, 0)        # Black
BIRD_WING = (255, 230, 150)   # Lighter Yellow

# Physics
GRAVITY = 0.4
JUMP_STRENGTH = -8
MAX_FALL_SPEED = 10
ROTATION_SPEED = 3

pygame.init()
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Vector")
CLOCK = pygame.time.Clock()
FONT = pygame.font.SysFont('Arial Rounded MT Bold', 40) 

class Bird:
    def __init__(self):
        self.x = 80
        self.y = HEIGHT // 2
        self.width = 34
        self.height = 24
        self.velocity = 0
        self.angle = 0
        self.wing_angle = 0 # For animation
        
    def jump(self):
        self.velocity = JUMP_STRENGTH
        self.angle = 20
        self.wing_angle = -45 # Wing snaps up

    def move(self):
        self.velocity += GRAVITY
        if self.velocity > MAX_FALL_SPEED:
            self.velocity = MAX_FALL_SPEED
        self.y += self.velocity

        # Rotation Logic
        if self.velocity < 0:
            self.angle = max(20, self.angle + 2) # Tilt up
        else:
            if self.angle > -90:
                self.angle -= ROTATION_SPEED # Nose dive

        # Wing Animation Logic
        if self.velocity < 0:
            self.wing_angle = -10 # Wing up while rising
        else:
            self.wing_angle = 5   # Wing down while falling

    def draw(self):
        # 1. Create a surface to draw the bird on
        # We make it larger than the bird to allow for rotation without clipping
        bird_surf = pygame.Surface((50, 50), pygame.SRCALPHA)
        
        # Center of the surface
        cx, cy = 25, 25 

        # A. Draw Beak (Triangle)
        pygame.draw.polygon(bird_surf, BIRD_BEAK, [(cx+10, cy-2), (cx+10, cy+8), (cx+22, cy+3)])

        # B. Draw Body (Ellipse)
        rect_body = pygame.Rect(cx-17, cy-12, 34, 24)
        pygame.draw.ellipse(bird_surf, BIRD_BODY, rect_body)
        
        # C. Draw Eye (Circle + Pupil)
        pygame.draw.circle(bird_surf, BIRD_EYE, (cx+8, cy-6), 8)       # White
        pygame.draw.circle(bird_surf, BIRD_PUPIL, (cx+10, cy-6), 3)    # Black pupil

        # D. Draw Wing (Ellipse)
        # We shift the wing Y position slightly based on velocity to simulate flapping
        wing_y_offset = -4 if self.velocity < 0 else 2
        pygame.draw.ellipse(bird_surf, BIRD_WING, (cx-12, cy + wing_y_offset, 18, 12))
        pygame.draw.ellipse(bird_surf, (200, 150, 0), (cx-12, cy + wing_y_offset, 18, 12), 1) # Wing outline

        # 2. Rotate the entire bird surface
        rotated_bird = pygame.transform.rotate(bird_surf, self.angle)
        
        # 3. Blit to screen at correct position
        rect = rotated_bird.get_rect(center=(self.x, self.y))
        SCREEN.blit(rotated_bird, rect)

    def get_mask(self):
        # A simple hitbox (slightly smaller than visual size for fairness)
        return pygame.Rect(self.x - 15, self.y - 10, 30, 20)

class Pipe:
    def __init__(self):
        self.gap = 160
        self.width = 70
        self.x = WIDTH + 10
        self.height = random.randint(50, HEIGHT - 50 - self.gap)
        self.passed = False

    def move(self):
        self.x -= 4

    def draw(self):
        # Top Pipe
        top_rect = pygame.Rect(self.x, 0, self.width, self.height)
        pygame.draw.rect(SCREEN, COLOR_PIPE, top_rect)
        pygame.draw.rect(SCREEN, COLOR_PIPE_BORDER, top_rect, 3) # Border
        
        # Pipe Cap (Top)
        cap_height = 30
        pygame.draw.rect(SCREEN, COLOR_PIPE, (self.x - 2, self.height - cap_height, self.width + 4, cap_height), border_radius=4)
        pygame.draw.rect(SCREEN, COLOR_PIPE_BORDER, (self.x - 2, self.height - cap_height, self.width + 4, cap_height), 3, border_radius=4)

        # Bottom Pipe
        bot_rect = pygame.Rect(self.x, self.height + self.gap, self.width, HEIGHT)
        pygame.draw.rect(SCREEN, COLOR_PIPE, bot_rect)
        pygame.draw.rect(SCREEN, COLOR_PIPE_BORDER, bot_rect, 3) # Border

        # Pipe Cap (Bottom)
        pygame.draw.rect(SCREEN, COLOR_PIPE, (self.x - 2, self.height + self.gap, self.width + 4, cap_height), border_radius=4)
        pygame.draw.rect(SCREEN, COLOR_PIPE_BORDER, (self.x - 2, self.height + self.gap, self.width + 4, cap_height), 3, border_radius=4)

    def collide(self, bird):
        bird_rect = bird.get_mask()
        top_rect = pygame.Rect(self.x, 0, self.width, self.height)
        bottom_rect = pygame.Rect(self.x, self.height + self.gap, self.width, HEIGHT)
        
        if bird_rect.colliderect(top_rect) or bird_rect.colliderect(bottom_rect):
            return True
        return False

def draw_text(text, font, color, x, y):
    img = font.render(text, True, color)
    # Add a black shadow for readability
    shadow = font.render(text, True, (0,0,0))
    
    rect = img.get_rect(center=(x, y))
    shadow_rect = shadow.get_rect(center=(x+2, y+2))
    
    SCREEN.blit(shadow, shadow_rect)
    SCREEN.blit(img, rect)

def main():
    bird = Bird()
    pipes = []
    score = 0
    running = True
    game_over = False

    SPAWNPIPE = pygame.USEREVENT
    pygame.time.set_timer(SPAWNPIPE, 1300)

    while running:
        # Background
        SCREEN.fill(COLOR_BG)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if not game_over:
                        bird.jump()
                    else:
                        main() 
            if event.type == SPAWNPIPE and not game_over:
                pipes.append(Pipe())

        if not game_over:
            bird.move()
            
            for pipe in pipes:
                pipe.move()
                pipe.draw()
                
                if pipe.collide(bird):
                    game_over = True
                
                if not pipe.passed and pipe.x < bird.x:
                    score += 1
                    pipe.passed = True
                
                if pipe.x + pipe.width < 0:
                    pipes.remove(pipe)

            bird.draw()
            
            # Floor/Ceiling collision
            if bird.y >= HEIGHT - 20 or bird.y <= 0:
                game_over = True

            draw_text(str(score), FONT, COLOR_TEXT, WIDTH // 2, 80)
            
        else:
            # Game Over visuals
            for pipe in pipes: pipe.draw()
            bird.draw()
            
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(150)
            overlay.fill((0,0,0))
            SCREEN.blit(overlay, (0,0))
            
            draw_text("GAME OVER", FONT, (255, 100, 100), WIDTH // 2, HEIGHT // 2 - 30)
            draw_text(f"Score: {score}", FONT, COLOR_TEXT, WIDTH // 2, HEIGHT // 2 + 30)
            draw_text("Press Space", pygame.font.SysFont('Arial', 20), COLOR_TEXT, WIDTH // 2, HEIGHT // 2 + 80)

        pygame.display.update()
        CLOCK.tick(FPS)

if __name__ == "__main__":
    main()
