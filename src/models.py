from flask_sqlalchemy import SQLAlchemy
from datetime import date
from sqlalchemy import String, Date, Boolean, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

db = SQLAlchemy()

#  User

class User(db.Model):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    first_name: Mapped[str] = mapped_column(String(70), nullable=False)

    favorites: Mapped[list["Favorite"]] = relationship("Favorite", back_populates="user")
    
    def serialize(self):
        return {
            "id": self.id, 
            "email": self.email,
            "first_name": self.first_name,
        }

# Planet

class Planet(db.Model):
    __tablename__ = "planet"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    climate: Mapped[str] = mapped_column(String(50))
    
    # One planet might have too many characters

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "climate": self.climate,
        }
            
#  people

class Character(db.Model):
    __tablename__ = "character"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    gender: Mapped[str] = mapped_column(String(20))
    
    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "gender": self.gender
        }

#  Favorite

class Favorite(db.Model):
    __tablename__ = "favorite"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))

    # A favorite one belongs to an unique user 
    user: Mapped["User"] = relationship("User", back_populates="favorites")

    # A favorite one might be realted to a character, a planet or even to a vehicle
    character_id: Mapped[int | None] = mapped_column(ForeignKey("character.id"), nullable=True)
    planet_id: Mapped[int | None] = mapped_column(ForeignKey("planet.id"), nullable=True)
    
    character: Mapped["Character"] = relationship("Character")
    planet: Mapped["Planet"] = relationship("Planet")
    
    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "character_id": self.character_id,
            "planet_id": self.planet_id,
        }
            


    

    

    
        

































