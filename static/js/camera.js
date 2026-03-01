const video = document.getElementById("video");
const statusMsg = document.getElementById("status");
const contador = document.getElementById("contador");
const miniaturas = document.getElementById("miniaturas");
const btn = document.getElementById("btn");

let fotos = [];

// Ativar câmera
navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" } })
    .then(stream => video.srcObject = stream)
    .catch(() => alert("Erro ao acessar câmera"));

btn.addEventListener("click", capturar);

function capturar() {

    if (fotos.length >= 5) return;

    btn.disabled = true;
    statusMsg.innerText = "Validando...";
    statusMsg.className = "status warn";

    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    const ctx = canvas.getContext("2d");
    ctx.drawImage(video, 0, 0);

    const imagem = canvas.toDataURL("image/jpeg", 0.8);

    fetch("/validar", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ imagem: imagem })
    })
    .then(res => res.json())
    .then(data => {

        if (data.status === "ok") {

            fotos.push(imagem);
            adicionarMiniatura(imagem);

            contador.innerText = `Foto ${fotos.length} de 5`;
            statusMsg.innerText = "Boa posição!";
            statusMsg.className = "status ok";

            if (fotos.length === 5) {
                enviarFotos();
            }

        } else {

            statusMsg.innerText = data.mensagem;
            statusMsg.className = "status error";
        }

        btn.disabled = false;
    })
    .catch(() => {
        statusMsg.innerText = "Erro ao validar.";
        statusMsg.className = "status error";
        btn.disabled = false;
    });
}

function adicionarMiniatura(imagem) {
    const img = document.createElement("img");
    img.src = imagem;
    miniaturas.appendChild(img);
}

function enviarFotos() {

    statusMsg.innerText = "Gerando arquivo...";
    statusMsg.className = "status warn";

    fetch("/upload", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ imagens: fotos })
    })
    .then(res => res.blob())
    .then(blob => {

        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "selfies.zip";
        a.click();

        statusMsg.innerText = "Processo finalizado!";
        statusMsg.className = "status ok";

        resetar();
    });
}

function resetar() {
    fotos = [];
    miniaturas.innerHTML = "";
    contador.innerText = "Foto 0 de 5";
}