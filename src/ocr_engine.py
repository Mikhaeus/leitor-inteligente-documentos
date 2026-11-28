
from paddleocr import PaddleOCR
import numpy as np


class OCREngine:
    def __init__(self):
        """Inicializa o modelo de reconhecimento de texto."""

        self.ocr = PaddleOCR(
            lang="pt",
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            use_textline_orientation=False,

            # Mantém os parâmetros que apresentaram
            # os melhores resultados nos testes.
            text_det_limit_side_len=1280,
            text_det_limit_type="min",
            text_det_thresh=0.1,
            text_det_box_thresh=0.5
        )

    def _validate_image(self, image):
        """Verifica se a imagem recebida é válida."""

        if image is None or not isinstance(image, np.ndarray):
            raise ValueError("Imagem inválida para reconhecimento.")

        if image.size == 0:
            raise ValueError("A imagem está vazia.")

        if image.ndim != 3 or image.shape[2] != 3:
            raise ValueError("A imagem deve possuir três canais de cor.")

    def _get_list(self, result, key):
        """Obtém um campo do resultado como lista."""

        value = result.get(key, [])

        if value is None:
            return []

        return list(value)

    def _normalize_polygon(self, polygon):
        """Converte um polígono para uma lista de coordenadas."""

        points = np.asarray(polygon)

        if points.size == 0:
            return None

        points = points.reshape(-1, 2)

        if len(points) < 4:
            return None

        return points.astype(float).tolist()

    def analyze(self, image):
        """
        Executa o OCR e conserva informações de duas etapas:

        1. Detecção: regiões localizadas na imagem.
        2. Reconhecimento: textos identificados nessas regiões.
        """

        self._validate_image(image)

        results = self.ocr.predict(image)

        if not results:
            return {
                "detections": [],
                "recognized": []
            }

        result = results[0]

        # Informações da etapa de detecção
        detection_polygons = self._get_list(result, "dt_polys")
        detection_scores = self._get_list(result, "dt_scores")

        detections = []

        for index, polygon in enumerate(detection_polygons):

            normalized_polygon = self._normalize_polygon(polygon)

            if normalized_polygon is None:
                continue

            score = (
                float(detection_scores[index])
                if index < len(detection_scores)
                else 0.0
            )

            detections.append({
                "polygon": normalized_polygon,
                "confidence": score
            })

        # Informações da etapa de reconhecimento
        texts = self._get_list(result, "rec_texts")
        scores = self._get_list(result, "rec_scores")
        boxes = self._get_list(result, "rec_boxes")
        recognition_polygons = self._get_list(result, "rec_polys")

        recognized = []

        for index, text in enumerate(texts):

            if not str(text).strip():
                continue

            score = (
                float(scores[index])
                if index < len(scores)
                else 0.0
            )

            polygon = None

            if index < len(recognition_polygons):
                polygon = self._normalize_polygon(
                    recognition_polygons[index]
                )

            box = None

            if index < len(boxes):
                box_array = np.asarray(
                    boxes[index]
                ).reshape(-1)

                if len(box_array) == 4:
                    box = box_array.astype(float).tolist()

            # Caso não exista uma caixa retangular,
            # tenta obtê-la a partir do polígono.
            if box is None and polygon is not None:
                points = np.asarray(polygon)

                box = [
                    float(points[:, 0].min()),
                    float(points[:, 1].min()),
                    float(points[:, 0].max()),
                    float(points[:, 1].max())
                ]

            if box is None:
                continue

            recognized.append({
                "text": str(text),
                "confidence": score,
                "box": box,
                "polygon": polygon
            })

        return {
            "detections": detections,
            "recognized": recognized
        }

    def recognize(self, image):
        """
        Mantém compatibilidade com o funcionamento anterior
        do projeto.
        """

        analysis = self.analyze(image)

        return analysis["recognized"]
