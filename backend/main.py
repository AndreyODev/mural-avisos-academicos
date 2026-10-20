from datetime import datetime
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from backend.models import AvisoEntrada, AvisoSaida

app = FastAPI(title="Mural de Avisos Acadêmicos")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

avisos: list[AvisoSaida] = []

@app.get("/api/avisos", response_model=list[AvisoSaida])
def listar_avisos() -> list[AvisoSaida]:
    return avisos

@app.post(
    "/api/avisos",
    response_model=AvisoSaida,
    status_code=status.HTTP_201_CREATED,
)
def publicar_aviso(aviso: AvisoEntrada) -> AvisoSaida:
    dados_aviso = aviso.model_dump()
    aviso_criado = AvisoSaida(
        **dados_aviso,
        id=len(avisos) + 1,
        publicado_em=datetime.now(),
    )
    avisos.append(aviso_criado)
    return aviso_criado