# Road/Background for the car game
import pygame as pg

class Road:
    def __init__(self, width=640, height=480):
        self.width = width
        self.height = height
        self.image = pg.image.load("assets/Road.png").convert_alpha()
        self.image = pg.transform.scale(self.image, (self.width, self.height))
        self.rect = self.image.get_rect(topleft=(0, 0))
        self.screen = pg.display.get_surface()  # Get the current screen surface
    
    def draw(self, screen):
        # Draw the road as the background
        screen.blit(self.image, self.rect)
