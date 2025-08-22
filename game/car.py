import pygame as pg
from random import randint

# Car object, movement, collision
class Car(pg.sprite.Sprite):
    def __init__(self, x, y, width, height, image_path):
        #create a Sprite object for the car
        super().__init__()
        self.image = pg.transform.scale(pg.image.load(image_path).convert_alpha(), (width, height))
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 200  # Speed of the car
        self.width = width
        self.height = height
        self.screen = pg.display.get_surface()  # Get the current screen surface
    
    def update(self, dx, dy, dt):
        # Update the car's position based on key presses
        self.rect.x += dx * self.speed * dt
        self.rect.y += dy * self.speed * dt
            
        # Keep the car within the screen bounds
        self.rect.x = max(0, min(self.rect.x, self.screen.get_width() - self.width))
        self.rect.y = max(0, min(self.rect.y, self.screen.get_height() - self.height))
        
        # # Check for collisions with obstacles
        # for obstacle in self.screen.obstacles:
        #     if self.rect.colliderect(obstacle.rect):
        #         print("Collision detected with obstacle!")
        #         # Handle collision (e.g., reduce health, end game, etc.)
        #         self.kill()

    def kill(self):
        # Make an explosion effect when the car is killed
        self.image = pg.transform.scale(pg.image.load("assets/Explosion.png").convert_alpha(), (self.width, self.height))
        self.rect = self.image.get_rect(center=self.rect.center)
        self.speed = 0  # Stop the car
        
        
        # Play explosion sound
        sound_choice = randint(1, 2)
        pg.mixer.init()
        if sound_choice == 1:
            pg.mixer.music.load("assets/BLM.wav")
            pg.mixer.music.set_volume(2.0)
        else:
            pg.mixer.music.load("assets/Cant_Breath.wav")
            pg.mixer.music.set_volume(2.0)
        
        pg.mixer.music.play()
        
    
    def draw(self, screen):
        screen.blit(self.image, self.rect)
    