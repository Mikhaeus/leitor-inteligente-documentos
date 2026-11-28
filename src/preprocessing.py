
import cv2
import numpy as np


def preprocess_image(image, blur_strength=3, block_size=21, c_value=10):
    """
    Prepara uma imagem de documento para o reconhecimento de texto.

    Operações:
    1. Conversão para escala de cinza.
    2. Redução de ruído com filtro Gaussiano.
    3. Binarização adaptativa.
    """

    if image is None or not isinstance(image, np.ndarray):
        raise ValueError("Imagem inválida ou não encontrada.")

    if image.size == 0:
        raise ValueError("A imagem está vazia.")

    # 1. Conversão para escala de cinza
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # 2. Redução de ruído
    blur_strength = max(1, int(blur_strength))

    if blur_strength % 2 == 0:
        blur_strength += 1

    denoised = cv2.GaussianBlur(
        gray,
        (blur_strength, blur_strength),
        0
    )

    # 3. Binarização adaptativa
    block_size = max(3, int(block_size))

    if block_size % 2 == 0:
        block_size += 1

    binary = cv2.adaptiveThreshold(
        denoised,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        block_size,
        int(c_value)
    )

    return {
        "gray": gray,
        "denoised": denoised,
        "binary": binary
    }

def crop_document(image, left, right, top, bottom):
    """
    Recorta a área selecionada pelo usuário.
    """

    if image is None or image.size == 0:
        raise ValueError("Imagem inválida para recorte.")

    height, width = image.shape[:2]

    x1 = int(width * left / 100)
    x2 = int(width * right / 100)
    y1 = int(height * top / 100)
    y2 = int(height * bottom / 100)

    if x2 <= x1 or y2 <= y1:
        raise ValueError("Os limites do recorte são inválidos.")

    return image[y1:y2, x1:x2].copy()


def enhance_contrast_clahe(image, clip_limit=2.0, tile_grid_size=(8, 8)):
    """
    Melhora o contraste local da imagem usando CLAHE.
    Preserva as cores e a geometria original.
    """

    if image is None or not isinstance(image, np.ndarray):
        raise ValueError("Imagem inválida para melhoria de contraste.")

    if image.size == 0:
        raise ValueError("A imagem está vazia.")

    # Converte a imagem para o espaço de cores LAB
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)

    # Separa os canais
    lightness, channel_a, channel_b = cv2.split(lab)

    # Aplica CLAHE somente no canal de luminosidade
    clahe = cv2.createCLAHE(
        clipLimit=float(clip_limit),
        tileGridSize=tile_grid_size
    )

    enhanced_lightness = clahe.apply(lightness)

    # Reconstrói a imagem colorida
    enhanced_lab = cv2.merge((
        enhanced_lightness,
        channel_a,
        channel_b
    ))

    return cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)


def correct_perspective(image):
    """
    Tenta detectar os quatro cantos da página e corrigir
    sua perspectiva. Se não encontrar um contorno adequado,
    retorna a imagem original.
    """

    if image is None or not isinstance(image, np.ndarray):
        raise ValueError("Imagem inválida para correção de perspectiva.")

    if image.size == 0:
        raise ValueError("A imagem está vazia.")

    height, width = image.shape[:2]
    original_area = height * width

    # Prepara a imagem para detectar as bordas
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)

    # Fecha pequenas interrupções nas bordas
    kernel = np.ones((5, 5), np.uint8)
    edges = cv2.dilate(edges, kernel, iterations=1)

    contours, _ = cv2.findContours(
        edges,
        cv2.RETR_LIST,
        cv2.CHAIN_APPROX_SIMPLE
    )

    contours = sorted(
        contours,
        key=cv2.contourArea,
        reverse=True
    )

    page_corners = None

    # Procura um contorno aproximadamente retangular
    for contour in contours[:20]:
        perimeter = cv2.arcLength(contour, True)

        approximation = cv2.approxPolyDP(
            contour,
            0.02 * perimeter,
            True
        )

        area = cv2.contourArea(contour)

        if len(approximation) != 4:
            continue

        if area < original_area * 0.20:
            continue

        if area > original_area * 0.98:
            continue

        if not cv2.isContourConvex(approximation):
            continue

        page_corners = approximation.reshape(4, 2).astype(
            np.float32
        )
        break

    # Se não encontrar uma página adequada, mantém a imagem
    if page_corners is None:
        return image.copy()

    # Organiza os quatro pontos: superior esquerdo,
    # superior direito, inferior direito e inferior esquerdo
    points = page_corners

    ordered = np.zeros((4, 2), dtype=np.float32)

    sums = points.sum(axis=1)
    differences = np.diff(points, axis=1).reshape(-1)

    ordered[0] = points[np.argmin(sums)]
    ordered[2] = points[np.argmax(sums)]
    ordered[1] = points[np.argmin(differences)]
    ordered[3] = points[np.argmax(differences)]

    top_left, top_right, bottom_right, bottom_left = ordered

    width_top = np.linalg.norm(top_right - top_left)
    width_bottom = np.linalg.norm(bottom_right - bottom_left)

    height_right = np.linalg.norm(bottom_right - top_right)
    height_left = np.linalg.norm(bottom_left - top_left)

    new_width = int(max(width_top, width_bottom))
    new_height = int(max(height_right, height_left))

    if new_width < 100 or new_height < 100:
        return image.copy()

    destination = np.array([
        [0, 0],
        [new_width - 1, 0],
        [new_width - 1, new_height - 1],
        [0, new_height - 1]
    ], dtype=np.float32)

    matrix = cv2.getPerspectiveTransform(
        ordered,
        destination
    )

    corrected = cv2.warpPerspective(
        image,
        matrix,
        (new_width, new_height)
    )

    return corrected
