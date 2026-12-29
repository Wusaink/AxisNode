from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="AxisNode API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restringir aos domínios oficiais antes de publicar.
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

class ChatRequest(BaseModel):
    message: str

@app.get("/health")
def health():
    return {"status": "ok", "name": "AxisNode"}

@app.post("/chat")
def chat(body: ChatRequest):
    # Ponto de integração: conectar aqui um modelo de IA real.
    # Não execute código enviado pelo usuário neste servidor.
    text = body.message.strip()
    if not text:
        return {"reply": "Envie uma mensagem para começar."}
    return {
        "reply": (
            "O núcleo da AxisNode recebeu sua mensagem. "
            "Este endpoint ainda usa uma resposta provisória; "
            "o próximo passo é conectar um modelo de linguagem real."
        )
    }
