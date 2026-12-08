from fastapi import APIRouter, Depends,HTTPException,status
from schemas.user import UserBase
from sqlalchemy.orm import Session
from db.database import get_db
from models.user import DbUser
from utils.auth_token import create_token
from utils.hash import hash_password,verify
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter(
    prefix='/auth',
    tags=['Auth']
)



# signup => Create User [POST]
@router.post('/')
def create_user(request : UserBase, db:Session = Depends(get_db)):
    user = DbUser(username = request.username, password=hash_password(request.password))

    db.add(user)
    db.commit()
    db.refresh(user)

    access_token = create_token({'sub':user.username})
    return {
        'access_token' : access_token
    }

    

@router.post('/login')
def login(request: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(DbUser).filter(DbUser.username == request.username).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid credentials"
        )

    if not verify(request.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password"
        )

    access_token = create_token({'sub': user.username})
    return {
        'access_token': access_token
    }