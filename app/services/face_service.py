import cv2
import numpy as np
from insightface.app import FaceAnalysis


MODEL_NAME = "buffalo_l"


face_app = FaceAnalysis(
    name=MODEL_NAME,
    providers=["CPUExecutionProvider"]
)


face_app.prepare(
    ctx_id=-1,
    det_thresh=0.5,
    det_size=(640, 640)
)


def get_embedding(
    image_bytes: bytes,
    strict: bool = True
) -> np.ndarray:
    """
    Generate a 512-dimensional normalized face embedding.

    strict=True:
        Registration mode.
        Exactly one clear face is required.

    strict=False:
        Recognition mode.
        If multiple clear faces exist,
        the largest face is selected.
    """

    image_array = np.frombuffer(
        image_bytes,
        dtype=np.uint8
    )

    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise ValueError(
            "Invalid image file"
        )

    faces = face_app.get(image)

    if len(faces) == 0:
        raise ValueError(
            "No face detected"
        )

    valid_faces = []

    for face in faces:

        det_score = float(
            face.det_score
        )

        x1, y1, x2, y2 = face.bbox

        face_width = x2 - x1
        face_height = y2 - y1

        if face_width < 60:
            continue

        if face_height < 60:
            continue

        if det_score < 0.60:
            continue

        valid_faces.append(face)

    if len(valid_faces) == 0:
        raise ValueError(
            "No clear face detected. "
            "Please use a clearer image."
        )

    if strict:

        if len(valid_faces) > 1:
            raise ValueError(
                "Multiple clear faces detected. "
                "Please upload an image containing "
                "only one person."
            )

        selected_face = valid_faces[0]

    else:

        selected_face = max(
            valid_faces,
            key=lambda face: (
                face.bbox[2] - face.bbox[0]
            ) * (
                face.bbox[3] - face.bbox[1]
            )
        )

    embedding = selected_face.normed_embedding

    if embedding is None:
        raise ValueError(
            "Could not generate face embedding"
        )

    embedding = np.asarray(
        embedding,
        dtype=np.float32
    )

    if embedding.shape[0] != 512:
        raise ValueError(
            f"Unexpected embedding dimension: "
            f"{embedding.shape[0]}"
        )

    return embedding