from pydantic import BaseModel, ConfigDict, Field, field_validator

class UserCreate(BaseModel):
    username: str = Field(
        min_length=2,
        max_length=50
    )
    
    password: str = Field(
        min_length=2,
        max_length=120
    )
    
class Token(BaseModel):
    access_token: str
    token_type: str

# Schema for incoming POST requests
class CountryCreate(BaseModel):
    # To strip leading and trailing whitespaces
    model_config = ConfigDict(
        str_strip_whitespace=True
    )
    
    name: str = Field(
        min_length=2,
        max_length=100
    )
    
    capital: str = Field(
        min_length=2,
        max_length=100
    )
    
    region: str = Field(
        min_length=2,
        max_length=100
    )
    # No ID because user shouldn't have to supply ID
    @field_validator("name")
        # Tells Pydantic that we want to validate the 'name' field with the upcoming validation logic
    @classmethod
        # This makes the validator a CLASS METHOD (function)
    def validate_country_name(cls, value):
        if value.isdigit():
            raise ValueError(
                "Country name cannot contain only numbers"
            )
            
        return value
    
# Schema for API responses
    # Only those fields will be displayed, in an API request, which are included in the response object
class CountryResponse(BaseModel):
    id: int
    # ID included because the database generates it after the user CREATES the country —> Moving on, the API includes it when responding  
    
    name: str
    capital: str 
    region: str
    
    model_config = ConfigDict(from_attributes=True)
    # from_attributes=True 
        # When we fetch a record, SQLAlchemy returns an object —> It is not a dictionary ORIGINALLY —> The 'from_attributes=True' allows Pydantic to read values directly from the object's attributes
        
        # Pydantic reads country.id, country.name, country.capital and so on, and constructs a valid response object
        

# Update Schema: Suitable for a PUT operation
# Why create a separate schema when it is identical to 'CountryCreate'?
    # 1. Different purposes
    # 2. After creating a country, we might want to add additional information during update which requires different set of fields than the ones used during creation
class CountryUpdate(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=100
    )
    capital: str = Field(
            min_length=2,
            max_length=100
    )
    region: str = Field(
            min_length=2,
            max_length=100
    )
    
    
class CountryPatch(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )
    # Why is 'default=None' important?
        # Consider:
            # {
                #"capital": Mumbai 
            # }
        # Pydantic accepts this request even though 'name' and 'region' are missing
        # That's exactly what we want from a PATCH schema
    
    capital: str | None = Field(
            default=None,
            min_length=2,
            max_length=100
    )
    
    region: str | None = Field(
            default=None,
            min_length=2,
            max_length=100
    )
    