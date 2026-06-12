from fastapi import FastAPI
from pydantic import BaseModel
from fastapi import UploadFile, File
import sqlite3

conn = sqlite3.connect("fintrack.db", check_same_thread=False)
cursor = conn.cursor()
app = FastAPI()

cursor.execute("""

CREATE TABLE IF NOT EXISTS expenses (

    id INTEGER PRIMARY KEY,
    
    date TEXT,

    amount INTEGER,

    category TEXT,
    
    description TEXT
            
)

""")
conn.commit()

cursor.execute(""" 
CREATE TABLE IF NOT EXISTS users (
               id INTEGER PRIMARY KEY,
               username TEXT UNIQUE,
               password_hash TEXT,
               admin INTEGER)
               """)
conn.commit()


class Expense(BaseModel):
    date:str
    amount:int
    category:str
    description:str

class Users(BaseModel):
    username:str
    password_hash:str


def expense_to_dict(row):
    return{
        "id": row[0],
        "date": row[1],
        "amount": row[2],
        "category": row[3],
        "description": row[4] }

@app.get("/")
def home():
    return ("welcome")

@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    return {
        "filename": file.filename,
        "content_type": file.content_type
    }

@app.get("/expenses")
def get_Expenses():
    cursor.execute("SELECT * FROM expenses")
    row = cursor.fetchall()
    res = []
    for r in row:
        res.append(expense_to_dict(r))
    return res

@app.post("/create")
def upload(expense: Expense):
    cursor.execute ("INSERT INTO expenses (date, amount, category, description) VALUES (?,?,?,?)",
    (expense.date, expense.amount, expense.category, expense.description))
    conn.commit()
    return{
        "date": expense.date,
        "amount": expense.amount, 
        "category": expense.category,
        "description": expense.description
    }

@app.post("/users/signup")
def make(users: Users):
    try:
        cursor.execute("INSERT INTO users (username, password_hash) VALUES (?,?)",
                    (users.username, users.password_hash))
        conn.commit()
        return "user created"
    except Exception:
        return "username taken"
    
@app.post("/user/login")
def login(users: Users):
    cursor.execute("SELECT * FROM users WHERE username =?",
                   (users.username,))
    row =cursor.fetchone()
    if row is None:
        return "User does not exsit"
    elif row[2] == users.password_hash:
        return "login sucessful"
    else:
        return "invaild username/password"


@app.put("/expenses/{id}")
def update(id:int,expense:Expense):
    cursor.execute("UPDATE expenses SET amount =?, category =?, description=? WHERE id =?",
                   ( expense.amount, expense.category, expense.description, id))
    conn.commit()
    return {"message": "updated"}

@app.get("/expenses/{id}")
def search(id:int):
    cursor.execute("SELECT * FROM expenses WHERE id = ?",
                   (id,))
    row = cursor.fetchone()
    if row is None:
        return {"error": "Expense not found"}
    return expense_to_dict(row)

@app.get("/stats/total")
def total_money():
    cursor.execute("SELECT SUM(amount) FROM expenses")
    row = cursor.fetchone()
    return row[0]

@app.get("/stats/highest")
def highest():
    cursor.execute('SELECT MAX(amount) FROM expenses')
    row = cursor.fetchone()
    return row[0]

@app.get("/stats/lowest")
def lowest():
    cursor.execute("SELECT MIN(amount) FROM expenses")
    row = cursor.fetchone()
    return row[0]

@app.get("/stats/count")
def expense_count():
    cursor.execute("SELECT COUNT (*) FROM expenses")
    row = cursor.fetchone()
    return row[0]

@app.get("/stats/average")
def average():
    cursor.execute("SELECT AVG(amount) FROM expenses")
    row = cursor.fetchone()
    return row[0]

@app.get("/stats/category")
def category_stats():
    cursor.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category")
    rows = cursor.fetchall()
    res = []
    for row in rows: 
        res.append({
            "category": row[0],
            "total": row[1]
        })
    return res

@app.delete("/expenses/{id}")
def delete(id:int):
    cursor.execute("DELETE FROM expenses WHERE id =?", (id,))
    conn.commit()
    return{
        "id":id
    }
        
@app.get("/expenses/category/{category}")
def get_expenses_by_category(category:str):
    cursor.execute("SELECT * FROM expenses WHERE category =?", (category,))
    row = cursor.fetchall()
    res = []
    for r in row:
        res.append(expense_to_dict(r))
    return res