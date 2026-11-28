
import streamlit as st
import cv2
import numpy as np
import time
import hashlib

from pathlib import Path

from src.preprocessing import (
    preprocess_image,
    crop_document,
    enhance_contrast_clahe,
    correct_perspective
)
from src.ocr_engine import OCREngine
from src.visualization import (
    draw_ocr_results,
    draw_diagnostic_overlay
)
from src.metrics import calculate_cer, calculate_wer


# CONFIGURAÇÃO DA INTERFACE

st.set_page_config(
    page_title="Leitor Inteligente de Documentos",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Leitor Inteligente de Documentos")

st.write(
    "Sistema de processamento de imagens e reconhecimento "
    "automático de textos utilizando inteligência artificial."
)


# INICIALIZAÇÃO DO MODELO

@st.cache_resource
def load_ocr():
    return OCREngine()


# CARREGAMENTO DAS IMAGENS

uploaded_file = st.file_uploader(
    "Envie sua própria imagem",
    type=["png", "jpg", "jpeg", "bmp"]
)

samples_directory = Path(__file__).resolve().parent / "data_samples"

sample_files = sorted(
    file for file in samples_directory.glob("*")
    if file.suffix.lower() in [".png", ".jpg", ".jpeg", ".bmp"]
)

sample_options = [None] + sample_files

selected_sample = st.selectbox(
    "Ou escolha uma imagem de teste",
    options=sample_options,
    format_func=lambda file: (
        "Selecione um exemplo..." if file is None else file.name
    )
)


# CONTROLES DE PROCESSAMENTO

st.sidebar.header("Área de análise da página")

left = st.sidebar.slider(
    "Limite esquerdo (%)",
    min_value=0,
    max_value=50,
    value=5
)

right = st.sidebar.slider(
    "Limite direito (%)",
    min_value=50,
    max_value=100,
    value=95
)

top = st.sidebar.slider(
    "Limite superior (%)",
    min_value=0,
    max_value=50,
    value=5
)

bottom = st.sidebar.slider(
    "Limite inferior (%)",
    min_value=50,
    max_value=100,
    value=95
)

st.sidebar.header("Configurações de processamento")

use_clahe = st.sidebar.checkbox(
    "Melhorar contraste para OCR (CLAHE)",
    value=False,
    help="Realça o contraste local da imagem antes do reconhecimento."
)

use_perspective = st.sidebar.checkbox(
    "Corrigir perspectiva da página",
    value=False,
    help="Tenta identificar os quatro cantos da página e corrigir sua perspectiva."
)

blur_strength = st.sidebar.slider(
    "Redução de ruído",
    min_value=1,
    max_value=9,
    value=3,
    step=2
)

block_size = st.sidebar.slider(
    "Tamanho da janela de binarização",
    min_value=3,
    max_value=51,
    value=21,
    step=2
)

c_value = st.sidebar.slider(
    "Ajuste da binarização",
    min_value=0,
    max_value=20,
    value=10
)

min_confidence = st.sidebar.slider(
    "Confiança mínima das detecções",
    min_value=0.0,
    max_value=1.0,
    value=0.50,
    step=0.05
)


# LEITURA DA IMAGEM

if uploaded_file is not None or selected_sample is not None:

    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
    else:
        file_bytes = selected_sample.read_bytes()

    # Identifica a imagem selecionada
    image_hash = hashlib.sha256(file_bytes).hexdigest()

    # Invalida resultados quando a imagem, o recorte
    # ou as opções de processamento mudam.
    analysis_signature = hashlib.sha256(
        repr((
            image_hash,
            left,
            right,
            top,
            bottom,
            use_clahe,
            use_perspective
        )).encode("utf-8")
    ).hexdigest()

    if st.session_state.get("analysis_signature") != analysis_signature:

        st.session_state["analysis_signature"] = analysis_signature

        for key in [
            "recognized_data",
            "diagnostic_recognized",
            "ocr_detections",
            "diagnostic_image",
            "processing_time",
            "reference_text",
            "evaluation_results"
        ]:
            st.session_state.pop(key, None)

    file_array = np.frombuffer(
        file_bytes,
        dtype=np.uint8
    )

    image = cv2.imdecode(
        file_array,
        cv2.IMREAD_COLOR
    )

    if image is None:
        st.error("Não foi possível carregar esta imagem.")
        st.stop()

    try:

        # Recorte da área selecionada
        cropped_image = crop_document(
            image,
            left,
            right,
            top,
            bottom
        )

        # Pré-processamento da área recortada
        processed = preprocess_image(
            cropped_image,
            blur_strength,
            block_size,
            c_value
        )

        st.subheader("Pré-processamento")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.image(
                cv2.cvtColor(image, cv2.COLOR_BGR2RGB),
                caption="Imagem original",
                use_container_width=True
            )

        with col2:
            st.image(
                processed["denoised"],
                caption="Imagem sem ruído",
                use_container_width=True
            )

        with col3:
            st.image(
                processed["binary"],
                caption="Imagem binarizada",
                use_container_width=True
            )


        # RECONHECIMENTO DE TEXTO

        st.subheader("Reconhecimento de texto")

        if st.button(
            "Executar reconhecimento",
            type="primary"
        ):

            with st.spinner(
                "Carregando IA e analisando documento..."
            ):

                start_time = time.perf_counter()

                ocr = load_ocr()

                # Define a imagem utilizada pelo OCR
                ocr_input_image = cropped_image.copy()

                if use_perspective:
                    ocr_input_image = correct_perspective(ocr_input_image)

                if use_clahe:
                    ocr_input_image = enhance_contrast_clahe(ocr_input_image)

                analysis = ocr.analyze(ocr_input_image)

                detections = analysis["detections"]
                diagnostic_recognized = analysis["recognized"]

                # Guarda os dados do diagnóstico nas coordenadas da imagem processada
                st.session_state["diagnostic_image"] = ocr_input_image.copy()
                st.session_state["ocr_detections"] = detections
                st.session_state["diagnostic_recognized"] = diagnostic_recognized

                # Cria cópias para preservar as coordenadas do diagnóstico
                recognized_data = []

                for item in diagnostic_recognized:
                    item_copy = item.copy()
                    item_copy["box"] = list(item["box"])
                    recognized_data.append(item_copy)

                # Ajusta as coordenadas dos textos para a imagem original
                height, width = image.shape[:2]

                offset_x = int(width * left / 100)
                offset_y = int(height * top / 100)

                for item in recognized_data:
                    box = item["box"]

                    box[0] += offset_x
                    box[2] += offset_x
                    box[1] += offset_y
                    box[3] += offset_y

                    item["box"] = box

                processing_time = (
                    time.perf_counter() - start_time
                )

                st.session_state["recognized_data"] = recognized_data
                st.session_state["processing_time"] = processing_time

                # Limpa avaliação anterior
                st.session_state.pop("evaluation_results", None)
                st.session_state.pop("reference_text", None)


        # EXIBIÇÃO DOS RESULTADOS

        if "recognized_data" in st.session_state:

            recognized_data = st.session_state["recognized_data"]

            processing_time = st.session_state["processing_time"]

            st.success("Análise concluída!")

            # Diagnóstico separado: detecção e reconhecimento
            detection_image, recognition_image = draw_diagnostic_overlay(
                st.session_state["diagnostic_image"],
                st.session_state["ocr_detections"],
                st.session_state["diagnostic_recognized"]
            )

            st.subheader("Diagnóstico do OCR")

            col_det, col_rec = st.columns(2)

            with col_det:
                st.markdown("**1. Regiões detectadas**")
                st.image(
                    cv2.cvtColor(detection_image, cv2.COLOR_BGR2RGB),
                    caption="Todas as regiões localizadas pelo detector",
                    use_container_width=True
                )
                st.metric(
                    "Total detectado",
                    len(st.session_state["ocr_detections"])
                )

            with col_rec:
                st.markdown("**2. Regiões reconhecidas**")
                st.image(
                    cv2.cvtColor(recognition_image, cv2.COLOR_BGR2RGB),
                    caption="Regiões nas quais o texto foi reconhecido",
                    use_container_width=True
                )
                st.metric(
                    "Total reconhecido",
                    len(st.session_state["diagnostic_recognized"])
                )

            # Aplica o filtro de confiança
            filtered_data = [
                item for item in recognized_data
                if item["confidence"] >= min_confidence
            ]

            # Imagem com caixas delimitadoras
            result_image = draw_ocr_results(
                image,
                recognized_data,
                min_confidence
            )

            st.subheader("Documento analisado")

            st.image(
                cv2.cvtColor(result_image, cv2.COLOR_BGR2RGB),
                use_container_width=True
            )

            st.caption(
                f"{len(filtered_data)} de {len(recognized_data)} "
                "detecções exibidas conforme o filtro de confiança."
            )

            st.subheader("Textos identificados")

            if filtered_data:

                full_text = "\n".join(
                    item["text"]
                    for item in filtered_data
                )

                st.text_area(
                    "Conteúdo reconhecido",
                    value=full_text,
                    height=250,
                    key="recognized_text_display"
                )

                average_confidence = np.mean([
                    item["confidence"]
                    for item in filtered_data
                ])

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Textos identificados",
                    len(filtered_data)
                )

                col2.metric(
                    "Confiança média",
                    f"{average_confidence * 100:.2f}%"
                )

                col3.metric(
                    "Tempo de processamento",
                    f"{processing_time:.2f} s"
                )

            else:
                st.warning(
                    "Nenhuma detecção atingiu o nível mínimo de confiança."
                )


            # AVALIAÇÃO DA QUALIDADE

            st.divider()

            st.subheader("Avaliação da qualidade do OCR")

            st.write(
                "Informe o texto original da imagem para comparar "
                "com o resultado reconhecido."
            )

            reference_text = st.text_area(
                "Texto original de referência",
                key="reference_text",
                height=150
            )

            if st.button("Calcular métricas de qualidade"):

                predicted_text = "\n".join(
                    item["text"]
                    for item in filtered_data
                )

                cer = calculate_cer(
                    reference_text,
                    predicted_text
                )

                wer = calculate_wer(
                    reference_text,
                    predicted_text
                )

                if cer is not None and wer is not None:

                    st.session_state["evaluation_results"] = {
                        "cer": cer,
                        "wer": wer
                    }

                else:
                    st.warning(
                        "Digite o texto original para calcular as métricas."
                    )

            # Exibição das métricas armazenadas
            if "evaluation_results" in st.session_state:

                results = st.session_state["evaluation_results"]

                col1, col2 = st.columns(2)

                col1.metric(
                    "CER — Erro por caractere",
                    f"{results['cer'] * 100:.2f}%"
                )

                col2.metric(
                    "WER — Erro por palavra",
                    f"{results['wer'] * 100:.2f}%"
                )

                st.caption(
                    "Quanto menores os valores de CER e WER, "
                    "melhor o reconhecimento. Valores podem ultrapassar 100%."
                )

    except Exception as error:

        st.error(
            f"Erro durante o processamento: {error}"
        )

else:

    st.info(
        "Envie uma imagem ou selecione um exemplo para começar."
    )
