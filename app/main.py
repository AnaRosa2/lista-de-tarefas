from fastapi import FastAPI

from app.routers import auth, tarefas, usuarios

app = FastAPI(title='Lista de Tarefas')

app.include_router(usuarios.router)
app.include_router(auth.router)
app.include_router(tarefas.router)


@app.get('/')
def read_root():
    return {'message': 'Olá, mundo!'}
