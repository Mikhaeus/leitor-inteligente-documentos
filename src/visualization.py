import cv2
import numpy as np


def draw_ocr_results(image, recognized_data, min_confidence=0.0):
    """
    Desenha caixas ao redor dos textos reconhecidos,
    considerando o nível mínimo de confiança.
    """

    if image is None or not isinstance(image, np.ndarray):
        raise ValueError("Imagem inválida para visualização.")

    output = image.copy()

    height, width = output.shape[:2]

    for item in recognized_data:

        if item["confidence"] < min_confidence:
            continue

        box = np.asarray(item["box"]).reshape(-1)

        if len(box) != 4:
            continue

        x1, y1, x2, y2 = map(int, box)

        x1 = max(0, min(x1, width - 1))
        y1 = max(0, min(y1, height - 1))
        x2 = max(0, min(x2, width - 1))
        y2 = max(0, min(y2, height - 1))

        cv2.rectangle(
            output,
            (x1, y1),
            (x2, y2),
            (0, 180, 0),
            2
        )

    return output



def draw_diagnostic_overlay(image, detections, recognized_data):
    """
    Gera duas imagens independentes:

    1. Todas as regiões detectadas pelo PaddleOCR, em laranja.
    2. Todas as regiões reconhecidas pelo PaddleOCR, em verde.
    """

    if image is None or not isinstance(image, np.ndarray):
        raise ValueError("Imagem inválida para diagnóstico.")

    detection_output = image.copy()
    recognition_output = image.copy()

    # IMAGEM 1: todas as regiões detectadas
    for item in detections:

        polygon = np.asarray(
            item["polygon"],
            dtype=np.int32
        ).reshape(-1, 1, 2)

        cv2.polylines(
            detection_output,
            [polygon],
            True,
            (0, 165, 255),
            2
        )

    # IMAGEM 2: regiões com texto reconhecido
    for item in recognized_data:

        polygon_data = item.get("polygon")

        if polygon_data is not None:

            polygon = np.asarray(
                polygon_data,
                dtype=np.int32
            ).reshape(-1, 1, 2)

            cv2.polylines(
                recognition_output,
                [polygon],
                True,
                (0, 200, 0),
                2
            )

        else:

            x1, y1, x2, y2 = map(
                int,
                item["box"]
            )

            cv2.rectangle(
                recognition_output,
                (x1, y1),
                (x2, y2),
                (0, 200, 0),
                2
            )

    return detection_output, recognition_output
