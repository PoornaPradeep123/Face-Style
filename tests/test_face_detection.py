
from types import SimpleNamespace

from face_detection import FaceDetection


def create_landmarks(length, cheek, forehead, jaw):
    """Create simulated landmarks for face-shape testing."""
    landmarks = [
        SimpleNamespace(x=0.0, y=0.0) for _ in range(455)
    ]

    # Use horizontal and vertical distances to create the ratios.
    landmarks[10] = SimpleNamespace(x=0.0, y=0.0)
    landmarks[152] = SimpleNamespace(x=0.0, y=length)

    landmarks[234] = SimpleNamespace(x=0.0, y=0.0)
    landmarks[454] = SimpleNamespace(x=cheek, y=0.0)

    landmarks[103] = SimpleNamespace(x=0.0, y=0.0)
    landmarks[332] = SimpleNamespace(x=forehead, y=0.0)

    landmarks[172] = SimpleNamespace(x=0.0, y=0.0)
    landmarks[397] = SimpleNamespace(x=jaw, y=0.0)

    return landmarks


def test_missing_landmarks_returns_unknown():
    detector = FaceDetection.__new__(FaceDetection)

    assert detector.get_face_shape(None) == "unknown"


def test_empty_landmarks_returns_unknown():
    detector = FaceDetection.__new__(FaceDetection)

    assert detector.get_face_shape([]) == "unknown"


def test_oblong_face_shape():
    detector = FaceDetection.__new__(FaceDetection)
    landmarks = create_landmarks(1.6, 1.0, 0.85, 0.80)

    assert detector.get_face_shape(landmarks) == "oblong"


def test_square_face_shape():
    detector = FaceDetection.__new__(FaceDetection)
    landmarks = create_landmarks(1.0, 1.0, 0.90, 0.90)

    assert detector.get_face_shape(landmarks) == "square"


def test_round_face_shape():
    detector = FaceDetection.__new__(FaceDetection)
    landmarks = create_landmarks(1.0, 1.0, 0.90, 0.70)

    assert detector.get_face_shape(landmarks) == "round"


def test_heart_face_shape():
    detector = FaceDetection.__new__(FaceDetection)
    landmarks = create_landmarks(1.3, 1.0, 0.95, 0.75)

    assert detector.get_face_shape(landmarks) == "heart"


def test_diamond_face_shape():
    detector = FaceDetection.__new__(FaceDetection)
    landmarks = create_landmarks(1.3, 1.0, 0.80, 0.70)

    assert detector.get_face_shape(landmarks) == "diamond"


def test_oval_face_shape():
    detector = FaceDetection.__new__(FaceDetection)
    landmarks = create_landmarks(1.3, 1.0, 1.0, 0.80)

    assert detector.get_face_shape(landmarks) == "oval"