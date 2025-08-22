import numpy as np
import cv2 as cv
import mediapipe as mp
import numpy as np
import matplotlib.pyplot as plt
from typing import Dict

def draw_landmarks_on_image(rgb_image, detection_result):
  face_landmarks_list = detection_result.face_landmarks
  annotated_image = np.copy(rgb_image)

  # Loop through the detected faces to visualize.
  for idx in range(len(face_landmarks_list)):
    face_landmarks = face_landmarks_list[idx]

    # Draw the face landmarks.
    face_landmarks_proto = landmark_pb2.NormalizedLandmarkList()
    face_landmarks_proto.landmark.extend([
      landmark_pb2.NormalizedLandmark(x=landmark.x, y=landmark.y, z=landmark.z) for landmark in face_landmarks
    ])

    solutions.drawing_utils.draw_landmarks(
        image=annotated_image,
        landmark_list=face_landmarks_proto,
        connections=mp.solutions.face_mesh.FACEMESH_TESSELATION,
        landmark_drawing_spec=None,
        connection_drawing_spec=mp.solutions.drawing_styles
        .get_default_face_mesh_tesselation_style())
    solutions.drawing_utils.draw_landmarks(
        image=annotated_image,
        landmark_list=face_landmarks_proto,
        connections=mp.solutions.face_mesh.FACEMESH_CONTOURS,
        landmark_drawing_spec=None,
        connection_drawing_spec=mp.solutions.drawing_styles
        .get_default_face_mesh_contours_style())
    solutions.drawing_utils.draw_landmarks(
        image=annotated_image,
        landmark_list=face_landmarks_proto,
        connections=mp.solutions.face_mesh.FACEMESH_IRISES,
          landmark_drawing_spec=None,
          connection_drawing_spec=mp.solutions.drawing_styles
          .get_default_face_mesh_iris_connections_style())

  return annotated_image

BaseOptions = mp.tasks.BaseOptions
FaceLandmarker = mp.tasks.vision.FaceLandmarker
FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
FaceLandmarkerResult = mp.tasks.vision.FaceLandmarkerResult
VisionRunningMode = mp.tasks.vision.RunningMode

class BlendshapeExtractor:
    def __init__(self):
        # Define blendshape categories for easy extraction
        self.eyebrow_blendshapes = [
            'browDownLeft', 'browDownRight', 'browInnerUp',
            'browOuterUpLeft', 'browOuterUpRight'
        ]
        
        self.eye_blendshapes = [
            'eyeBlinkLeft', 'eyeBlinkRight',
            'eyeLookDownLeft', 'eyeLookDownRight',
            'eyeLookInLeft', 'eyeLookInRight',
            'eyeLookOutLeft', 'eyeLookOutRight',
            'eyeLookUpLeft', 'eyeLookUpRight',
            'eyeSquintLeft', 'eyeSquintRight',
            'eyeWideLeft', 'eyeWideRight'
        ]
        
        self.mouth_blendshapes = [
            'jawForward', 'jawLeft', 'jawOpen', 'jawRight', 'mouthClose',
            'mouthDimpleLeft', 'mouthDimpleRight',
            'mouthFrownLeft', 'mouthFrownRight',
            'mouthFunnel', 'mouthLeft',
            'mouthLowerDownLeft', 'mouthLowerDownRight',
            'mouthPressLeft', 'mouthPressRight',
            'mouthPucker', 'mouthRight',
            'mouthRollLower', 'mouthRollUpper',
            'mouthShrugLower', 'mouthShrugUpper',
            'mouthSmileLeft', 'mouthSmileRight',
            'mouthStretchLeft', 'mouthStretchRight',
            'mouthUpperUpLeft', 'mouthUpperUpRight'
        ]
        
        self.other_blendshapes = [
            'cheekPuff', 'cheekSquintLeft', 'cheekSquintRight',
            'noseSneerLeft', 'noseSneerRight'
        ]

    def extract_blendshape_data(self, result: FaceLandmarkerResult) -> Dict:
        """Extract and organize blendshape data from MediaPipe result."""
        if not result.face_blendshapes or len(result.face_blendshapes) == 0:
            return None
            
        # Use blendshapes for the first detected face
        blendshapes = result.face_blendshapes[0]
        
        # Organize into categories
        extracted_data = {
            'eyebrows': {},
            'eyes': {},
            'mouth': {},
            'other': {}
        }
        
        for blendshape in blendshapes:
            category_name = blendshape.category_name
            score = blendshape.score
            
            if category_name in self.eyebrow_blendshapes:
                extracted_data['eyebrows'][category_name] = score
            elif category_name in self.eye_blendshapes:
                extracted_data['eyes'][category_name] = score
            elif category_name in self.mouth_blendshapes:
                extracted_data['mouth'][category_name] = score
            elif category_name in self.other_blendshapes:
                extracted_data['other'][category_name] = score
        
        return extracted_data
    
    def get_game_relevant_data(self, extracted_data: Dict) -> Dict:
        """Convert blendshape data to game-relevant metrics for the car game."""
        if not extracted_data:
            return None

        # Eye blink detection → braking
        blink_left = extracted_data['eyes'].get('eyeBlinkLeft', 0.0)
        blink_right = extracted_data['eyes'].get('eyeBlinkRight', 0.0)
        average_blink = (blink_left + blink_right) / 2.0

        # Gaze direction → steering
        gaze_left = extracted_data['eyes'].get('eyeLookOutLeft', 0.0) + extracted_data['eyes'].get('eyeLookInRight', 0.0)
        gaze_right = extracted_data['eyes'].get('eyeLookOutRight', 0.0) + extracted_data['eyes'].get('eyeLookInLeft', 0.0)
        gaze_up = extracted_data['eyes'].get('eyeLookUpLeft', 0.0) + extracted_data['eyes'].get('eyeLookUpRight', 0.0)
        gaze_down = extracted_data['eyes'].get('eyeLookDownLeft', 0.0) + extracted_data['eyes'].get('eyeLookDownRight', 0.0)

        steering = 0.0
        total_horizontal = gaze_left + gaze_right
        if total_horizontal > 0:
            steering = (gaze_right - gaze_left) / total_horizontal

        vertical_control = 0.0
        total_vertical = gaze_up + gaze_down
        if total_vertical > 0:
            vertical_control = (gaze_up - gaze_down) / total_vertical

        # Eyebrow movement → boost/furrow
        eyebrow_raise = (
            extracted_data['eyebrows'].get('browOuterUpLeft', 0.0) +
            extracted_data['eyebrows'].get('browOuterUpRight', 0.0) +
            extracted_data['eyebrows'].get('browInnerUp', 0.0)
        ) / 3.0
        eyebrow_furrow = (
            extracted_data['eyebrows'].get('browDownLeft', 0.0) +
            extracted_data['eyebrows'].get('browDownRight', 0.0)
        ) / 2.0

        # Smile detection → fun effects
        mouth_smile = (
            extracted_data['mouth'].get('mouthSmileLeft', 0.0) +
            extracted_data['mouth'].get('mouthSmileRight', 0.0)
        ) / 2.0

        return {
            "steering": steering,            # -1 (left) → +1 (right)
            "vertical": vertical_control,    # -1 (down) → +1 (up)
            "blink": average_blink,          # 0 to 1 (brake trigger)
            "eyebrow_raise": eyebrow_raise,  # 0 to 1 (boost trigger)
            "eyebrow_furrow": eyebrow_furrow,# 0 to 1 (stress/brake)
            "smile": mouth_smile             # 0 to 1 (special trigger)
        }

class EyeTracker():
    def __init__(self):
        self.cap = cv.VideoCapture(0)
        self.model_path = "assets/face_landmarker.task"  
        self.options = FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=self.model_path),
        running_mode=VisionRunningMode.LIVE_STREAM, output_face_blendshapes=True, min_tracking_confidence=0.50, 
        min_face_presence_confidence=0.50, min_face_detection_confidence=0.50, 
        result_callback=self.extract_result)
        self.landmaker = FaceLandmarker.create_from_options(self.options)
        self.frame_timestamp_ms = 0
        self.latest_result = None
        self.latest_image = None
        self.latest_game_data = None
        self.blendshape_extractor = BlendshapeExtractor()
        
    def run(self):
        if not self.cap.isOpened():
            print("Cannot open camera")
            return
        
        try:
            while True:
                # Capture frame-by-frame
                ret, frame = self.cap.read()
                if not ret:
                    print("Can't receive frame (stream end?). Exiting ...")
                    break
                
                # Convert BGR to RGB for MediaPipe
                rgb_frame = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
                self.landmaker.detect_async(mp_image, self.frame_timestamp_ms)
                self.frame_timestamp_ms += 33
                yield self.latest_game_data
                        
                # Display the latest results in the main thread
                # if self.latest_result is not None and self.latest_image is not None:
                #     bgr_image = cv.cvtColor(self.latest_image, cv.COLOR_RGB2BGR)
                    
                #     if self.latest_result.face_landmarks:
                #         # Draw landmarks directly on the BGR image
                #         for face_landmarks in self.latest_result.face_landmarks:
                #             for landmark in face_landmarks:
                #                 x = int(landmark.x * bgr_image.shape[1])
                #                 y = int(landmark.y * bgr_image.shape[0])
                #                 cv.circle(bgr_image, (x, y), 1, (0, 255, 0), -1)
                    
                #     cv.imshow('Face Landmarker Result', bgr_image)
                # else:
                #     # Show the original frame if no results yet
                #     cv.imshow('Face Landmarker Result', frame)
                    
                # if cv.waitKey(1) == ord('q'):
                #     break
                
        finally:
            self.cap.release()
            cv.destroyAllWindows()
            
    # Create a face landmarker instance with the live stream mode:
    def extract_result(self, result: FaceLandmarkerResult, output_image: mp.Image, timestamp_ms: int):
        # Just store the results - don't do any OpenCV operations here
        self.latest_result = result
        self.latest_image = output_image.numpy_view()
        
        if result.face_landmarks:
            extracted_data = self.blendshape_extractor.extract_blendshape_data(result)
            relevant_data = self.blendshape_extractor.get_game_relevant_data(extracted_data)
        
            if relevant_data:
                self.latest_game_data = relevant_data
            
        
        
    