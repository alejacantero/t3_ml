const video = document.getElementById("video");
const canvas = document.getElementById("canvas");

const contexto = canvas.getContext("2d");

const iniciar = document.getElementById("iniciar");
const detener = document.getElementById("detener");

const contador = document.getElementById("contador");
const estado = document.getElementById("estado");

const csrfToken = document.getElementById("csrf-token").value;

let stream = null;
let activo = false;
let procesando = false;


iniciar.addEventListener("click", async () => {

    try {

        estado.textContent = "Solicitando acceso a la cámara...";

        stream = await navigator.mediaDevices.getUserMedia({
            video: {
                facingMode: "user",
                width: { ideal: 640 },
                height: { ideal: 480 }
            },
            audio: false
        });

        video.srcObject = stream;

        await video.play();

        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;

        activo = true;

        iniciar.disabled = true;
        detener.disabled = false;

        estado.textContent = "Cámara activa";

        procesarImagen();

    } catch (error) {

        estado.textContent = "No se pudo acceder a la cámara.";

        console.error(error);

    }

});


async function procesarImagen() {

    if (!activo) {
        return;
    }

    if (!procesando && video.readyState >= 2) {

        procesando = true;

        try {

            contexto.drawImage(
                video,
                0,
                0,
                canvas.width,
                canvas.height
            );

            const imagen = canvas.toDataURL("image/jpeg", 0.65);

            const respuesta = await fetch("/detectar/", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },

                body: JSON.stringify({
                    imagen: imagen
                })

            });

            const datos = await respuesta.json();

            if (!respuesta.ok) {
                throw new Error(datos.error || "Error en la detección");
            }

            if (activo) {

                contador.textContent = datos.rostros;

                estado.textContent = "Detección en tiempo real";

                const imagenProcesada = new Image();

                imagenProcesada.onload = () => {

                    if (activo) {

                        contexto.clearRect(
                            0,
                            0,
                            canvas.width,
                            canvas.height
                        );

                        contexto.drawImage(
                            imagenProcesada,
                            0,
                            0,
                            canvas.width,
                            canvas.height
                        );

                    }

                };

                imagenProcesada.src =
                    "data:image/jpeg;base64," + datos.imagen;

            }

        } catch (error) {

            estado.textContent = "Error al procesar la imagen.";

            console.error(error);

        } finally {

            procesando = false;

        }

    }

    if (activo) {
        setTimeout(procesarImagen, 400);
    }

}


detener.addEventListener("click", () => {

    activo = false;

    if (stream) {

        stream.getTracks().forEach(track => {
            track.stop();
        });

    }

    video.srcObject = null;

    contexto.clearRect(
        0,
        0,
        canvas.width,
        canvas.height
    );

    contador.textContent = "0";

    estado.textContent = "Cámara desactivada";

    iniciar.disabled = false;
    detener.disabled = true;

});