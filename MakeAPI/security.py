import jwt
from jwt.exceptions import InvalidTokenError
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
import os
from pwdlib import PasswordHash

load_dotenv() 

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

password_hash = PasswordHash.recommend()

# Generate a password hash
def hash_password(password: str) -> str:
    return password_hash.hash(password)

# Verify original and hashed password -> Returns either True or False
def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    return password_hash.verify(
        plain_password,
        hashed_password
    )
    
def create_access_tokens(data: dict):
    to_encode = data.copy()
    # Creates a copy of the information we want to put inside the token
    
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    # Sets the expiration time to 30 minutes from the current time
    
    to_encode.update({
        "exp": expire
    })
    # Adds the expiration timestamp to the payload
    
    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )
    # Uses PyJWT to generate the signed token
    # The function returns the generated JWT string
    
    return encoded_jwt


def verify_access_token(token: str):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )
        # PyJWT checks the token's signature and validates it
        
        username = payload.get("sub")
        # Retrieves the subject from the token
        
        if username is None:
            return None
        # If the token is invalid, expired or otherwise fails verification, we return None
        
        return username
    
    except InvalidTokenError:
        return None