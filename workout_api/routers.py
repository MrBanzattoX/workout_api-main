from fastapi import APIRouter
from workout_api.atleta.controller import router as atleta
from workout_api.categorias.controller import router as categorias
from workout_api.centro_treinamento.controller import router as centro_treinamento
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from workout_api.configs.database import get_db
from workout_api.atleta.models import Atleta
from fastapi_pagination import Page, paginate

api_router = APIRouter()
api_router.include_router(atleta, prefix='/atletas', tags=['atletas'])
api_router.include_router(categorias, prefix='/categorias', tags=['categorias'])
api_router.include_router(centro_treinamento, prefix='/centros_treinamento', tags=['centros_treinamento'])


router = APIRouter()

#@router.get("/atleta", response_model=Page[AtletaResponseSchema])
def listar_atletas(
    nome: str = Query(None),
    cpf: str = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Atleta)
    if nome:
        query = query.filter(Atleta.nome.ilike(f"%{nome}%"))
    if cpf:
        query = query.filter(Atleta.cpf == cpf)
    return paginate(query.all())
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

@router.post("/atleta", status_code=201)
def criar_atleta(atleta: AtletaCreateSchema, db: Session = Depends(get_db)): # type: ignore
    novo_atleta = Atleta(**atleta.dict())
    db.add(novo_atleta)
    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        if "cpf" in str(e.orig):
            raise HTTPException(status_code=303, detail=f"Já existe um atleta cadastrado com o cpf: {atleta.cpf}")
        raise HTTPException(status_code=500, detail="Erro ao salvar atleta")
    return {"msg": "Atleta criado com sucesso"}
