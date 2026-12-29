# AxisNode API

Ambiente recomendado: Python 3.11 ou superior.

Instalação:
```bash
python -m venv .venv
pip install -r requirements.txt
uvicorn main:app --reload
```

Teste:
- GET http://127.0.0.1:8000/health
- POST http://127.0.0.1:8000/chat com JSON {"message":"Olá"}

Antes de publicar: restringir CORS, adicionar limites de requisição, autenticação, logs sem dados sensíveis e proteção contra abuso.
