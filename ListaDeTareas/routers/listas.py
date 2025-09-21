from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates

from database import get_db
from models import Tarea

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/tareas", response_class=HTMLResponse)
def lista_tareas(request: Request, db: Session = Depends(get_db)):
    pendientes = db.query(Tarea).filter(Tarea.estado == False).order_by(Tarea.id.desc()).all()
    completadas = db.query(Tarea).filter(Tarea.estado == True).order_by(Tarea.id.desc()).all()
    return templates.TemplateResponse("lista.html", {
        "request": request,
        "pendientes": pendientes,
        "completadas": completadas
    })

@router.get("/tareas/completadas", response_class=HTMLResponse)
def lista_completadas(request: Request, db: Session = Depends(get_db)):
    tareas = db.query(Tarea).filter(Tarea.estado == True).order_by(Tarea.id.desc()).all()
    return templates.TemplateResponse("completadas.html", {
        "request": request,
        "tareas": tareas
    })

# Botón/acción para marcar como hecha/pendiente y volver a donde estabas
@router.post("/tareas/{tarea_id}/toggle")
def toggle_tarea(tarea_id: int, next: str = Form("/tareas"), db: Session = Depends(get_db)):
    tarea = db.get(Tarea, tarea_id)
    if tarea:
        tarea.estado = not tarea.estado
        db.add(tarea)
        db.commit()
    # Recarga la vista de lista
    return RedirectResponse(url=next, status_code=303)
