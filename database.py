

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-65ac3ec0323a4141aa6404e87087f70d-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEyNDEwNDUsInAiOnsicm9hIjp7Im5zIjpbIjAxOWViYTNkLTU3MDEtN2ZkYi1hODRhLTAyNDY1YmNjNTI0OCJdfSwicnciOnsibnMiOlsiMDE5ZWJhM2QtNTcwMS03ZmRiLWE4NGEtMDI0NjViY2M1MjQ4Il19fSwicmlkIjoiYzBiYTRjNmUtMmU5OC00ZmJmLThkMTctNjRhMWQyZTFkODViIn0.OEeLe7U4wAR03DhwvFXfXvtMyoEUpNEIwjjHqEtMlh78hysQOW0IMmA72O27fOX3kXz-d1tJobZ_cOMn5FE2BQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

