from fastapi import FastAPI, Request, Depends, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Tarea
from routers import listas

app = FastAPI()

# DB: crear tablas al inicio
Base.metadata.create_all(bind=engine)

# Templates y estáticos
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Incluir router con las listas
app.include_router(listas.router)

# 1) Inicio (menú)
@app.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# 2) Formulario (alta de tarea)
@app.get("/tareas/nueva", response_class=HTMLResponse)
def form_tarea(request: Request):
    return templates.TemplateResponse("form.html", {"request": request})

@app.post("/tareas/nueva", response_class=HTMLResponse)
def crear_tarea(
    request: Request,
    titulo: str = Form(...),
    descripcion: str = Form(""),
    db: Session = Depends(get_db),
):
    tarea = Tarea(titulo=titulo.strip(), descripcion=descripcion.strip(), estado=False)
    db.add(tarea)
    db.commit()
    db.refresh(tarea)
    # Redirijo a la lista
    return templates.TemplateResponse(
        "form.html",
        {"request": request, "ok": True, "tarea": tarea}
    )
