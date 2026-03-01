from flask import Flask, render_template, request, send_file, jsonify
import base64
import zipfile
from io import BytesIO
import uuid
import os
import cv2
import numpy as np

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024  # 20MB

# ==========================
# FUNÇÕES DE VALIDAÇÃO
# ==========================

def validar_nitidez(imagem_bytes):
    img = cv2.imdecode(np.frombuffer(imagem_bytes, np.uint8), cv2.IMREAD_GRAYSCALE)
    if img is None:
        return 0
    return cv2.Laplacian(img, cv2.CV_64F).var()

def detectar_rosto(imagem_bytes):
    img = cv2.imdecode(np.frombuffer(imagem_bytes, np.uint8), cv2.IMREAD_GRAYSCALE)
    if img is None:
        return []

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    if face_cascade.empty():
        return []

    faces = face_cascade.detectMultiScale(
        img,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(100, 100)
    )

    return faces


# ==========================
# ROTAS
# ==========================

@app.route("/")
def index():
    return render_template("camera.html")


# 🔹 Validar foto individual
@app.route("/validar", methods=["POST"])
def validar():

    data = request.get_json()

    if not data or "imagem" not in data:
        return jsonify(status="erro", mensagem="Nenhuma imagem enviada."), 400

    imagem = data["imagem"]

    if not imagem.startswith("data:image/jpeg;base64,"):
        return jsonify(status="erro", mensagem="Formato inválido."), 400

    try:
        imagem_base64 = imagem.split(",")[1]
        imagem_bytes = base64.b64decode(imagem_base64)
    except:
        return jsonify(status="erro", mensagem="Erro ao processar imagem."), 400

    # Nitidez
    if validar_nitidez(imagem_bytes) < 100:
        return jsonify(status="erro", mensagem="Imagem borrada."), 400

    # Rosto
    faces = detectar_rosto(imagem_bytes)

    if len(faces) == 0:
        return jsonify(status="erro", mensagem="Nenhum rosto detectado."), 400

    if len(faces) > 1:
        return jsonify(status="erro", mensagem="Apenas uma pessoa na foto."), 400

    (x, y, w, h) = faces[0]

    if w < 120 or h < 120:
        return jsonify(status="erro", mensagem="Aproxime o rosto."), 400

    return jsonify(status="ok")


# 🔹 Receber as 5 fotos e gerar ZIP
@app.route("/upload", methods=["POST"])
def upload():

    data = request.get_json()

    if not data or "imagens" not in data:
        return "Nenhuma imagem enviada.", 400

    imagens = data["imagens"]

    if len(imagens) != 5:
        return "Envie exatamente 5 fotos.", 400

    memoria_zip = BytesIO()

    with zipfile.ZipFile(memoria_zip, "w", zipfile.ZIP_DEFLATED) as zipf:

        for i, imagem in enumerate(imagens):

            imagem_base64 = imagem.split(",")[1]
            imagem_bytes = base64.b64decode(imagem_base64)

            nome = f"selfie_{i+1}_{uuid.uuid4().hex}.jpg"
            zipf.writestr(nome, imagem_bytes)

    memoria_zip.seek(0)

    return send_file(
        memoria_zip,
        mimetype="application/zip",
        as_attachment=True,
        download_name="selfies.zip"
    )
    
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)