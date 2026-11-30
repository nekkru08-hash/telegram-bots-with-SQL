import asyncpg
import os
from dotenv import load_dotenv


load_dotenv()
conn = None


async def connect_db():
    global conn

    try:
        conn = await asyncpg.create_pool(
        database = os.getenv('DB_NAME'),
        user = os.getenv('DB_USER'),
        password = os.getenv('DB_PASSWORD'),
        host = os.getenv('DB_HOST'),
        port = os.getenv('DB_PORT'),
    )
        print('Connected to db')
    except Exception as e:
        print(e, ' didnt conect to db')


async def create_table():
    try:
        await conn.execute(""" Create table if not exists notes(
        id serial primary key,
        note_text text not null,
        price numeric(10,2) not null check (price>0),
        decription text not null,
        create_at timestamp default CURRENT_TIMESTAMP
    )
""")
        print("Tables Created")
    except Exception as e:
        print("ERROR: ",e)



async def add_notes(text,price,decription):
    try:
        await conn.execute("Insert into notes(note_text,price,decription) values($1, $2,$3)",text,price,decription)
        print("Uspewno")
        return True
    except Exception as e:
        print("ERROR: ",e)
        return False

async def get_all_notes():
    try:
        notes = await conn.fetch("Select * from notes")
        return notes
    except Exception as e:
        print("ERROR: ",e)
        return []

async def delete_by_id(id):
    try:
        note = await conn.fetchrow("SELECT * FROM notes WHERE id = $1", id)
        if not note:
            return False              
        await conn.execute("DELETE FROM notes WHERE id = $1", id)
        return True
    except Exception as e:
        print("ERROR: ", e)
        return False