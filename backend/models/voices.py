from config.database import Base
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

class Voice(Base):
    __tablename__ = "voices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    voice_name = Column(String)
    path = Column(String)

    song_id = Column(Integer, ForeignKey("songs.id"))
    song = relationship("Song", back_populates="voices")