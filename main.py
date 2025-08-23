# Entry point for Pygame + Mediapipe + streaming
from face_tracking.eye_tracker import EyeTracker
from game.game_loop import CarGame
import signal 
import sys

def sig_handler(signum, frame):
    print("Signal handler called with signal:", signum)
    sys.exit(0)
    
def main():
    signal.signal(signal.SIGINT, sig_handler)
    # eye_tracker = EyeTracker()
    # eye_data_generator = eye_tracker.run()
    game = CarGame()
    game.run()
    try:
        while game.running == True:
            continue
            # game_data = next(eye_data_generator)
            # if game_data:
            #     print(game_data)
    except KeyboardInterrupt:
        print("KeyboardInterrupt caught, exiting gracefully.")
    
if __name__ == "__main__":
    main()
