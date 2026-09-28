from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session


app = FastAPI()


class User(BaseModel):
	id: int
	first_name: str
	last_name: str
	age: int


class Job_offers(BaseModel):
	id: int
	title: int
	description: str

@app.get("/")
def get_root():
	return "hello"

@app.get("/users")
def get_users():
	return "No users for the moment"