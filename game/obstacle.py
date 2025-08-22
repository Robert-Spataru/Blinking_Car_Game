# Obstacle class for the car game
import pygame as pg

class Obstacle(pg.sprite.Sprite):
    def __init__(self, x, y, width, height, image_path):
        super().__init__()
        self.image = pg.transform.scale(pg.image.load(image_path).convert_alpha(), (width, height))
        self.rect = self.image.get_rect(center=(x, y))
        self.width = width
        self.height = height
        self.round = 1
        self.speed = 150 # Speed of the obstacle. Speed will increase every round.
        self.speed_increase = 25
        self.screen = pg.display.get_surface()  # Get the current screen surface
    
    def update(self, dt, round):
        # Update obstacle position or state if needed
        self.rect.y += self.speed * dt
        
        # Check if the obstacle is off-screen. If so, remove it.
        if self.rect.top > self.screen.get_height():
            self.kill()
            
        # Increase speed every round
        if round > self.round:
            self.round = round
            self.speed += self.speed_increase
        
    
    def draw(self, screen):
        screen.blit(self.image, self.rect)
    