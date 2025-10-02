from fastapi import FastAPI, HTTPException, status
from sqlmodel import SQLModel
from typing import List, Optional

class User(SQLModel):
    id: int
    username: str
    password: str 
    email: Optional[str] = None
    is_active: bool = True

class UserCreate(SQLModel):
    username: str
    password: str
    email: Optional[str] = None
    is_active: bool = True

class UserUpdate(SQLModel):
    username: Optional[str] = None
    email: Optional[str] = None
    is_active: Optional[bool] = None

class UserPublic(SQLModel):
    id: int
    username: str
    email: Optional[str] = None
    is_active: bool = True

class LoginCredentials(SQLModel):
    username: str
    password: str

db_users: List[User] = [
    User(id=1, username="admin", password="admin", email="admin@gmail.com", is_active=True),
    User(id=2, username="Dario", password="abc", email="dario@gmai.com", is_active=True),
]
next_user_id = 3 

app = FastAPI(
    title="API para hackearla.com",
    description="Puro user y contraseña"
)

@app.post("/users", tags=["Users"])
def create_user(user_create: UserCreate):
    global next_user_id
    new_user = User(
        id=next_user_id,
        **user_create.dict())
    db_users.append(new_user)
    next_user_id += 1
    return new_user

@app.get("/users",tags=["Users"])
def list_users():
    return [UserPublic.from_orm(user) for user in db_users]

@app.get("/users/{user_id}", tags=["Users"])
def get_user(user_id: int):
    user = next((u for u in db_users if u.id == user_id), None)
    if user:  
        return UserPublic.from_orm(user)
    else:
        return {"message": "Error: Usuario no encontrado."}

@app.put("/users/{user_id}", tags=["Users"])
def update_user(user_id: int, user_update: UserUpdate):
    user = next((u for u in db_users if u.id == user_id), None)
    if user:
        update_data = user_update.dict(exclude_unset=True)  
        for key, value in update_data.items():
            setattr(user, key, value)
        return {"message": f"Usuario con id {user_id} actualizado exitosamente."}
    else: 
        return {"message": "Error: Usuario no encontrado."}

@app.delete("/users/{user_id}", tags=["Users"])
def delete_user(user_id: int):
    user_to_delete = next((u for u in db_users if u.id == user_id), None)
    if user_to_delete: 
        db_users.remove(user_to_delete) 
        return {"message": f"Usuario con id {user_id} ha sido eliminado."}
    else: 
        return {"message": "Error: Usuario no encontrado."}

@app.post("/login", tags=["Authentication"])
def login(credentials: LoginCredentials):
    user = next((u for u in db_users if u.username == credentials.username), None)
    if user and user.password == credentials.password:
        if user.is_active:
            return {"message": "login successful"}
        else:
            return {"message": "Login fallido: la cuenta está inactiva."}
    else:
        return {"message": "Invalid credentials"}

@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Bienvenido al proyecto del primer parcial :("}
