
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np


class FaceDetection:

    def __init__(self):

        model_path = (
            Path(__file__).resolve().parent
            / "models"
            / "face_landmarker.task"
        )

        if not model_path.exists():
            raise FileNotFoundError(
                f"Face model not found: {model_path}"
            )

        options = mp.tasks.vision.FaceLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=str(model_path)
            ),
            running_mode=mp.tasks.vision.RunningMode.IMAGE,
            num_faces=1,
            min_face_detection_confidence=0.6,
            min_face_presence_confidence=0.6
        )

        self.detector = (
            mp.tasks.vision.FaceLandmarker.create_from_options(
                options
            )
        )

    def detect_face(self, image_bytes):

        try:
            image_array = np.frombuffer(
                image_bytes,
                dtype=np.uint8
            )

            image = cv2.imdecode(
                image_array,
                cv2.IMREAD_COLOR
            )

            if image is None:
                return None

            height, width = image.shape[:2]

            if height < 100 or width < 100:
                return None

            rgb_image = cv2.cvtColor(
                image,
                cv2.COLOR_BGR2RGB
            )

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb_image
            )

            result = self.detector.detect(mp_image)

            if not result.face_landmarks:
                return None

            return result.face_landmarks[0]

        except Exception as error:
            print("Face detection error:", error)
            return None

    def get_face_shape(self, landmarks):

        if landmarks is None or len(landmarks) < 455:
            return "unknown"

        points = landmarks

        def distance(first, second):

            return float(np.linalg.norm([
                points[first].x - points[second].x,
                points[first].y - points[second].y
            ]))

        # Facial measurements.
        face_length = distance(10, 152)
        cheek_width = distance(234, 454)
        forehead_width = distance(103, 332)
        jaw_width = distance(172, 397)

        measurements = [
            face_length,
            cheek_width,
            forehead_width,
            jaw_width
        ]

        # Validate measurements.
        if not all(
            np.isfinite(value) and value > 0
            for value in measurements
        ):
            return "unknown"

        # Calculate normalized ratios.
        length_ratio = face_length / cheek_width
        forehead_ratio = forehead_width / cheek_width
        jaw_ratio = jaw_width / cheek_width

        # Reject unreliable measurements.
        if not (
            0.85 <= length_ratio <= 2.0
            and 0.50 <= forehead_ratio <= 1.20
            and 0.50 <= jaw_ratio <= 1.20
        ):
            return "unknown"

        # Face-shape estimation.
        if length_ratio >= 1.55:
            return "oblong"

        if length_ratio <= 1.12:

            if jaw_ratio >= 0.85:
                return "square"

            return "round"

        if (
            forehead_ratio >= 0.90
            and jaw_ratio <= 0.78
        ):
            return "heart"

        if (
            cheek_width > forehead_width
            and cheek_width > jaw_width
            and length_ratio >= 1.20
        ):
            return "diamond"

        if (
            1.20 <= length_ratio < 1.55
            and 0.78 <= forehead_ratio <= 1.05
            and 0.72 <= jaw_ratio <= 0.95
        ):
            return "oval"

        return "unknown"

    def close(self):

        if hasattr(self, "detector"):
            self.detector.close()
