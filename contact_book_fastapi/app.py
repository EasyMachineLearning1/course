from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
import uvicorn
from fastapi.staticfiles import StaticFiles

import database
from models import ContactCreate, ContactUpdate

# ============ LIFESPAN (современный способ) ============
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Это STARTUP - выполняется ПЕРЕД запуском
    print("\n" + "="*50)
    print("🚀 ЗАПУСК ПРИЛОЖЕНИЯ")
    print("="*50)
    
    # Инициализируем БД (создаёт таблицу и тестовые данные)
    await database.init_db()
    
    # Проверяем БД и выводим информацию
    await database.check_db()  # <-- Теперь эта функция должна быть в database.py
    
    yield  # <-- Здесь приложение работает
    
    # Это SHUTDOWN - выполняется ПОСЛЕ остановки
    print("🛑 Приложение остановлено")

# Создаём приложение с lifespan
app = FastAPI(
    title="Книга контактов",
    description="Простая информационная система для управления контактами",
    lifespan=lifespan
)

# Подключаем шаблоны
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    contacts = await database.get_all_contacts()
    return templates.TemplateResponse("index.html", {"request": request, "contacts": contacts})

@app.get("/add", response_class=HTMLResponse)
async def add_form(request: Request):
    return templates.TemplateResponse("add.html", {"request": request})

@app.post("/add")
async def add_contact(
    name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(...),
    category: str = Form("Личное")
):
    await database.create_contact(name, phone, email, category)
    return RedirectResponse(url="/", status_code=303)

@app.get("/edit/{contact_id}", response_class=HTMLResponse)
async def edit_form(request: Request, contact_id: int):
    contact = await database.get_contact_by_id(contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Контакт не найден")
    return templates.TemplateResponse("edit.html", {"request": request, "contact": contact})

@app.post("/edit/{contact_id}")
async def edit_contact(
    contact_id: int,
    name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(...),
    category: str = Form(...)
):
    await database.update_contact(contact_id, name, phone, email, category)
    return RedirectResponse(url="/", status_code=303)

@app.get("/delete/{contact_id}")
async def delete_contact(contact_id: int):
    await database.delete_contact(contact_id)
    return RedirectResponse(url="/", status_code=303)


@app.get("/api/contacts")
async def api_get_contacts():
    return await database.get_all_contacts()

@app.get("/api/contacts/{contact_id}")
async def api_get_contact(contact_id: int):
    contact = await database.get_contact_by_id(contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Контакт не найден")
    return contact

@app.post("/api/contacts")
async def api_create_contact(contact: ContactCreate):
    contact_id = await database.create_contact(
        contact.name, contact.phone, contact.email, contact.category
    )
    return {"id": contact_id, **contact.dict()}

@app.put("/api/contacts/{contact_id}")
async def api_update_contact(contact_id: int, contact: ContactUpdate):
    existing = await database.get_contact_by_id(contact_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Контакт не найден")
    await database.update_contact(
        contact_id, contact.name, contact.phone, contact.email, contact.category
    )
    return {"message": "Контакт обновлён"}

@app.delete("/api/contacts/{contact_id}")
async def api_delete_contact(contact_id: int):
    await database.delete_contact(contact_id)
    return {"message": "Контакт удалён"}

@app.get("/search", response_class=HTMLResponse)
async def search(request: Request, q: str = ""):
    """Страница результатов поиска"""
    if q:
        contacts = await database.search_contacts(q)
    else:
        contacts = []
    return templates.TemplateResponse("search.html", {
        "request": request, 
        "contacts": contacts,
        "query": q
    })

# ============ ЗАПУСК ============
if __name__ == "__main__":
    # Здесь reload=True работает, потому что мы запускаем через python app.py
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)