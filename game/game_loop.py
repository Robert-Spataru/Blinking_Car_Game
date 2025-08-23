import pygame as pg 
from game.road import Road
from game.obstacle import Obstacle
from game.car import Car
from random import randint
from face_tracking.eye_tracker import EyeTracker


class CarGame:
    def __init__(self):
        pg.init()
        self.screen = pg.display.set_mode((640, 480))
        pg.display.set_caption("Car Blinking Tracker")
        self.clock = pg.time.Clock()
        self.running = True
        self.car = Car(320, 400, 50, 75, "assets/Police.png") 
        self.road = Road()  
        self.obstacles = pg.sprite.Group()
        self.score = 0
        self.dx = 0
        self.dy = 0
        self.dt = 0

        # --- obstacle spawning system ---
        self.obstacle_timer = 0
        self.spawn_interval = 2.0  # Start: 1 obstacle every 2 seconds
        self.min_spawn_interval = 0.5  # Don’t let it get faster than 0.5s
        self.spawn_acceleration = 0.001  # How much faster spawning gets per frame

    def handle_keyboard_input(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.running = False
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.running = False
                if event.key == pg.K_LEFT:
                    self.dx = -1 
                elif event.key == pg.K_RIGHT:
                    self.dx = 1
                elif event.key == pg.K_UP:
                    self.dy = -1
                elif event.key == pg.K_DOWN:
                    self.dy = 1
            if event.type == pg.KEYUP:
                if event.key in (pg.K_LEFT, pg.K_RIGHT, pg.K_UP, pg.K_DOWN):
                    self.dx = 0
                    self.dy = 0

    def handle_face_input(self, eye_data_generator):
        # game data
        # "steering": steering,            # -1 (left) → +1 (right)
        # "vertical": vertical_control,    # -1 (down) → +1 (up)
        # "blink": average_blink,          # 0 to 1 (brake trigger)
        # "eyebrow_raise": eyebrow_raise,  # 0 to 1 (boost trigger)
        # "eyebrow_furrow": eyebrow_furrow,# 0 to 1 (stress/brake)
        # "smile": mouth_smile             # 0 to 1 (special trigger)
        game_data = next(eye_data_generator)
        # if game_data:
        #     print(game_data)
        
        # start with horizontal and vertical steering first
        if game_data is None:
            dx = 0
            dy = 0
        else:
            dx = game_data["steering"]
            dy = game_data["vertical"]
        self.dx = dx
        self.dy = dy
        
    
    def spawn_obstacles(self):
        obstacle_width = 30
        obstacle_height = 30
        x = randint(0, self.screen.get_width() - obstacle_width)
        image_choice = randint(1, 2)
        if image_choice == 1:
            image_path = "assets/George1.png"
        else:
            image_path = "assets/George2.png"
        obstacle = Obstacle(x, -obstacle_height, obstacle_width, obstacle_height, image_path)
        self.obstacles.add(obstacle)
        
    def run(self):
        eye_tracker = EyeTracker()
        eye_data_generator = eye_tracker.run()
        while self.running:
            # --- time step ---
            self.dt = self.clock.tick(60) / 1000  
            self.obstacle_timer += self.dt

            # --- gradually speed up spawns ---
            if self.obstacle_timer >= self.spawn_interval:
                self.spawn_obstacles()
                self.obstacle_timer = 0
                # decrease spawn interval slowly (but not too fast)
                self.spawn_interval = max(self.min_spawn_interval, self.spawn_interval - self.spawn_acceleration)

            # --- input ---
            #self.handle_keyboard_input()
            self.handle_face_input(eye_data_generator)
            
            # --- update ---
            self.car.update(self.dx, self.dy, self.dt)
            self.obstacles.update(self.dt, 1)  # you can drop `round` if not used

            # --- collision ---
            if pg.sprite.spritecollide(self.car, self.obstacles, False):
                self.car.kill()
                self.running = False
                font = pg.font.Font(None, 74)
                text = font.render("Game Over", True, (255, 0, 0))
                text_rect = text.get_rect(center=(self.screen.get_width() // 2, self.screen.get_height() // 2))
                self.screen.blit(text, text_rect)
                pg.display.flip()
                pg.time.wait(2000)  

            # --- draw ---
            self.screen.fill((50, 100, 50))
            self.road.draw(self.screen)
            self.car.draw(self.screen)
            self.obstacles.draw(self.screen)
            
            # debug info
            font = pg.font.Font(None, 36)
            debug_text = font.render(f"Spawn Interval: {self.spawn_interval:.2f}s Obstacles: {len(self.obstacles)}", True, (255, 255, 255))
            self.screen.blit(debug_text, (10, 10))
            
            pg.display.flip()

# def main():
#     game = CarGame()
#     game.run()
    
# if __name__ == "__main__":
#     main()