from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import Annotated, Literal
import models
from database import SessionLocal, engine
from models import Movie, MovieCreate, MovieUpdate

app = FastAPI()

models.Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

@app.get('/movies')
def read_all_movies(db: db_dependency):
    return db.query(Movie).all()

@app.get('/movies/sort')
def sort_movies(db: db_dependency,sort_by: Literal["duration", "rating"] = "rating",order: Literal["asc", "desc"] = "desc"):
    query = db.query(Movie)
    column = getattr(Movie, sort_by)
    if order == "desc":
        query = query.order_by(column.desc())
    else:
        query = query.order_by(column.asc())

    return query.all()

@app.get('/movies/{movie_id}')
def read_specific_movie(db: db_dependency, movie_id: int):
    movie = db.query(Movie).filter(Movie.movie_id == movie_id).first()
    if movie is not None:
        return movie
    else:
        raise HTTPException(status_code=404, detail='Movie not found')


@app.post('/create_movies', status_code=201)
def create_movie(db: db_dependency, new_movie: MovieCreate):
    existing_movie = db.query(Movie).filter(Movie.movie_id == new_movie.movie_id).first()
    if existing_movie is not None:
        raise HTTPException(
            status_code=400, 
            detail=f'Movie with movie_id {new_movie.movie_id} already exists.'
    )

    movie_model = Movie(**new_movie.model_dump())
    db.add(movie_model)
    db.commit()
    db.refresh(movie_model)

    return movie_model

@app.put('/movies/{movie_id}')
def update_movie(db: db_dependency, movie_id: int, update_data: MovieUpdate):
    movie = db.query(Movie).filter(Movie.movie_id == movie_id).first()

    if movie is None:
        raise HTTPException(status_code=404, detail='Movie not found')

    for key, value in update_data.model_dump().items():
        setattr(movie, key, value)

    db.commit()
    db.refresh(movie)

    return movie

@app.delete('/movies/{movie_id}')
def delete_movie(db: db_dependency, movie_id: int):
    movie = db.query(Movie).filter(Movie.movie_id == movie_id).first()

    if movie is None:
        raise HTTPException(status_code=404, detail='Movie not found')

    db.delete(movie)
    db.commit()

    return JSONResponse(status_code=200, content={'message': 'Movie deleted successfully'})