import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Load the secrets from the .env file immediately
load_dotenv()

# 1. Grab the database URL from the .env file
DATABASE_URL = os.environ.get("DATABASE_URL")

# 2. Create the "engine" that talks to the database
engine = create_engine(DATABASE_URL)

# 3. Create a session factory to handle individual conversations with the DB
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. Create a base class for our models
Base = declarative_base()

# 5. Dependency to give each API request its own database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
