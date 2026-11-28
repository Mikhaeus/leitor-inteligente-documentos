
import re


def normalize_text(text):
    """Normaliza espaços e letras para comparação."""

    text = str(text).lower().strip()
    text = re.sub(r"\s+", " ", text)

    return text


def calculate_edit_distance(reference, predicted):
    """Calcula a distância de edição entre duas sequências."""

    rows = len(reference) + 1
    cols = len(predicted) + 1

    matrix = [[0] * cols for _ in range(rows)]

    for i in range(rows):
        matrix[i][0] = i

    for j in range(cols):
        matrix[0][j] = j

    for i in range(1, rows):
        for j in range(1, cols):

            cost = (
                0
                if reference[i - 1] == predicted[j - 1]
                else 1
            )

            matrix[i][j] = min(
                matrix[i - 1][j] + 1,
                matrix[i][j - 1] + 1,
                matrix[i - 1][j - 1] + cost
            )

    return matrix[-1][-1]


def calculate_cer(reference, predicted):
    """Calcula a taxa de erro por caractere."""

    reference = normalize_text(reference)
    predicted = normalize_text(predicted)

    if not reference:
        return None

    errors = calculate_edit_distance(
        reference,
        predicted
    )

    return errors / len(reference)


def calculate_wer(reference, predicted):
    """Calcula a taxa de erro por palavra."""

    reference_words = normalize_text(reference).split()
    predicted_words = normalize_text(predicted).split()

    if not reference_words:
        return None

    errors = calculate_edit_distance(
        reference_words,
        predicted_words
    )

    return errors / len(reference_words)
