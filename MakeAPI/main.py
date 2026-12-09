from fastapi import FastAPI, Depends, HTTPException, status, Path, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import select

from database import engine, Base, get_db
from models import Country, User
from schemas import CountryCreate, CountryResponse, CountryUpdate, CountryPatch, UserCreate, Token
from security import hash_password, verify_password, verify_access_token, create_access_tokens

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="login"
)
# What does 'tokenUrl' mean?
    # It identifies the endpoint where users obtain their access token

# Initialize FastAPI
app = FastAPI(title="Countries Database API")

# CORSMiddleware Configurations
origins = [
    "http://localhost:5500"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Create database tables
Base.metadata.create_all(bind=engine)


@app.post("/register", status_code=201)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        User.username == user_data.username
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Username already exists"
        )
        
    hashed_password = hash_password(
        user_data.password
    )
    
    new_user = User(
        username=user_data.username,
        hashed_password=hashed_password
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return{
        "message": "User registered successfully"
    }


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    user_id = verify_access_token(token)
    
    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    user = db.query(User).filter(
        User.id == int(user_id)
    ).first()
    
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="User not found or inactive",
            headers={"WWW-Authenticate": "Bearer"}
        )
        
    return user


@app.post("/login", response_model=Token)
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.username == form_data.username
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    if not verify_password(
        form_data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="User account is inactive"
        )

    access_token = create_access_tokens(
        data={
            "sub": str(user.id)
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
    # What happens during login?
        # 1. Client sends username and password.
        # 2. Backend retrieves the user from SQLite.
        # 3. Argon2 verifies the supplied password.
        # 4. PyJWT creates a signed access token.
        # 5. Client receives the access token.
    
@app.post("/profile")
def get_profile(
    current_user: User = Depends(get_current_user)
        # This is DEPENDENCY INJECTION
        # Before executing the endpoint, FastAPI executes get_current_user
        # If the token is invalid, execution stops and FastAPI returns an error
        # If the token is valid, the authenticated user is passed to the endpoint
):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "role": current_user.role
    }


def get_admin_user(
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=401,
            detail="Admin access required"
        )
    
    return current_user



# GET: Retrieve all countries
@app.get("/countries", response_model=list[CountryResponse])
def get_countries(
    name: str | None = None, 
    region: str | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100), 
        # Because users shouldn't be able to request a negative offset or an excessively large number of records
    db: Session = Depends(get_db)
):
    # The 'region' parameter is optional here
    
    # What does str | None mean?
        # It means the parameter can either contain a string or be None
    statement = select(Country)

    if name:
        statement = statement.where(
            Country.name.ilike(f"%{name}%")
        )

    if region:
        statement = statement.where(Country.region == region)

    statement = statement.offset(offset).limit(limit)

    countries = db.scalars(statement).all()
    return countries


# GET: Retrieve a country by ID
@app.get("/countries/{country_id}", response_model=CountryResponse)
# {country_id} is a path parameter which assigns IDs dynamically
def get_country(country_id: int = Path(ge=1), db: Session = Depends(get_db)):

    country = db.get(Country, country_id)

    if country is None:
        raise HTTPException(
            status_code=404,
            detail="Country not found"
            # If someone requests 'GET/countries/100' and our database contains only 4 countries, then the above 'detail' will be printed with a 404 error
        )
    
    return country
    # The above code is conceptually similar to 
        # SELECT * FROM countries
        # WHERE id = 2;

    # Notice that we're not manually writing SQL here — SQLAlchemy handles the database interaction through its .db session

# GET: Retrieve a country by name
@app.get("/countries/{country_name}", response_model=CountryResponse)
def get_country_by_name(country_name: str, db: Session = Depends(get_db)):
    statement = select(Country).where(Country.name == country_name)
    country = db.scalars(statement).first()
    
    if country is None:
            raise HTTPException(
                status_code = 404,
                detail="Country not found"
            )
            
    return country

# POST: Create a new country
@app.post(
    "/countries",
    response_model=CountryResponse, 
        # It tells FastAPI what structure the response should follow
    status_code=status.HTTP_201_CREATED
        # It specifies HTTP 201 Created when the resource is successfully created
) 
# Decorator ends above
def add_country(
    new_country: CountryCreate,
        # This is where Pydantic comes in picture
        # FastAPI understands that the request body should conform to the 'CountryCreate' scheme —> It validates the JSON before executing the endpoint function 
    db: Session = Depends(get_db)
):

    # SQLAlchemy Object 
    country = Country(
        name=new_country.name,
        capital=new_country.capital,
        region=new_country.region
    )

    # We are using CountryCreate (from schemas.py) to validate incoming data and Country (models.py) to create an actual database object
    
    try:
        db.add(country)
        db.commit()
        db.refresh(country)

    except Exception:
        db.rollback()
        raise

    return country


# PUT: Update an existing country
@app.put("/countries/{country_id}", response_model=CountryResponse)
def update_country(
    country_id: int,
    updated_country: CountryCreate,
    db: Session = Depends(get_db)
):

    country = db.get(Country, country_id)

    if country is None:
        raise HTTPException(
            status_code=404,
            detail="Country not found"
        )

    country.name = updated_country.name
    country.capital = updated_country.capital
    country.region = updated_country.region

    db.commit()
    db.refresh(country)

    return country

@app.patch(
    "/countries/{country_id}",
    response_model=CountryResponse
)
def patch_country(
    country_id: int,
    country_data: CountryPatch,
    db: Session = Depends(get_db)
):
    # 1. Find the country
    db_country = db.query(Country).filter(
        Country.id == country_id
    ).first()
    
    # 2. Check whether it exists
    if db_country is None:
        raise HTTPException(
            status_code=404,
            detail="Country not found"
        )
    
    # 3. Extract only supplied fields
    update_data = country_data.model_dump(
        exclude_unset=True
        # exclude_unset=True to avoid overwriting data in the database
    )
    
    # 4. Reject any empty updates
    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )
        
    # 5. Update the database object
    for field, value in update_data.items():
        setattr(db_country, field, value)
        
    # 6. Save changes
    db.commit()
    db.refresh(db_country)
    
    # 7. Return updated country
    return db_country


# DELETE: Delete a country
@app.delete("/countries/{country_id}", status_code=204)
    # HTTP 204 NO CONTENT means the request was successfully processed, but the server has no response body to return
def delete_country(
    country_id: int, 
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    country = db.get(Country, country_id)

    if country is None:
        raise HTTPException(
            status_code=404,
            detail="Country not found"
        )

    db.delete(country)
    db.commit()

    return None
    # Returning 'None' is the standard practice when deleting a database record over an API


# When a request reaches this function, FastAPI extracts the Bearer token from the Authorization header and supplies it as token
def get_token(token: str = Depends(oauth2_scheme)):
    return token