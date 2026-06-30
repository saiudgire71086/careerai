from sqlalchemy import Column, Integer, String, Text, ForeignKey
from db import Base

class User(Base):
    __tablename__= "users"

    id= Column(Integer, primary_key=True, autoincrement=True)
    email= Column(String(100), unique=True)
    password= Column(String(255))

class Report(Base):
    __tablename__= "reports"

    id= Column(Integer, primary_key=True, autoincrement=True)
    user_id= Column(Integer, ForeignKey("users.id"))
    resume_text=Column(Text)
    result= Column(Text)


if __name__ == "__main__":
    from db import engine
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully!")
