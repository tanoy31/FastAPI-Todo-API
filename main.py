from fastapi import FastAPI,Depends,HTTPException
from sqlalchemy.orm import Session
import models
from database import engine,SessionLocal
from typing import Annotated,Optional
from models import Todos,User
from pydantic import BaseModel,Field
from fastapi.responses import JSONResponse
from router import auth,admin
from router.auth import get_current_user

app=FastAPI()
models.Base.metadata.create_all(bind=engine)
app.include_router(auth.router)
app.include_router(admin.router)

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

class Todo(BaseModel):
    title:str
    description:str=Field(max_length=100)
    priority:int=Field(gt=0,lt=6)
    completed:bool

class Update_Todo(BaseModel):
    title:Optional[str]=Field(default=None)
    description:Optional[str]=Field(max_length=100,default=None)
    priority:Optional[int]=Field(gt=0,lt=6,default=None)
    completed:Optional[bool]=Field(default=None)

db_dependency=Annotated[Session,Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_current_user)]

@app.get("/view")
def get_data(user:user_dependency,db:db_dependency):
    if user is None:
        raise HTTPException(status_code=401,detail="Failed Authentication")
    return db.query(Todos).filter(Todos.owner_id==user.get('id')).all()

@app.get("/view/{todo_id}")
def get_single_data(user:user_dependency,db:db_dependency,todo_id:int):

    if user is None:
        raise HTTPException(status_code=401,detail="Failed Authentication")
    #collecting all using 1st filter,then select the
    specific_result= db.query(Todos).filter(Todos.owner_id==user.get('id')).filter(Todos.id==todo_id).first()

    if(specific_result is not None):
        return specific_result
    else:
        raise HTTPException(status_code=404,detail="Id not found in database")

@app.post("/create")
def get_data(user:user_dependency,db:db_dependency,new_todo:Todo):
    if user is None:
        raise HTTPException(status_code=401,detail="Failed Authentication")
    
    todo_model=Todos(**new_todo.model_dump(),owner_id=user.get('id'))
    db.add(todo_model)
    db.commit()
    db.refresh(todo_model)
    
    return JSONResponse(status_code=201,content=f"Todo created successfully. Todo id i{todo_model.id}")

@app.put("/edit/{todo_id}")
def update_data(user:user_dependency,db:db_dependency,todo_id:int,update_todo:Update_Todo):
    if user is None:
        raise HTTPException(status_code=401,detail="Failed Authentication")
    
    todo= db.query(Todos).filter(Todos.owner_id==user.get('id')).filter(Todos.id==todo_id).first()
    
    if todo is None:
        raise HTTPException(status_code=404,detail="Id not found in database")
    update_data=update_todo.model_dump(exclude_unset=True)

    for key,value in update_data.items():
        setattr(todo,key,value)
    db.commit()
    return JSONResponse(status_code=201,content="todo updated successfully")

@app.delete('/delete/{todo_id}')
def delete(user:user_dependency,db:db_dependency, todo_id:int):
    if user is None:
        raise HTTPException(status_code=401,detail="Failed Authentication")
    
    todo= db.query(Todos).filter(Todos.owner_id==user.get('id')).filter(Todos.id==todo_id).first()
    if todo is None:
        raise HTTPException(status_code=404,detail="Id not found in database")

    db.query(Todos).filter(Todos.id==todo_id).delete()
    db.commit()
    return JSONResponse(status_code=201,content="todo deleted successfully")   

@app.get("/user")
def view_profile(user:user_dependency,db:db_dependency):
    if user is None:
        raise HTTPException(status_code=401,detail="Failed Authentication")
    return db.query(User).filter(User.id==user.get('id')).first()