import sqlalchemy
from sqlalchemy import orm
from .db_session import SqlAlchemyBase


class Favorite(SqlAlchemyBase):
    __tablename__ = 'favorites'

    id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True, autoincrement=True)
    user_id = sqlalchemy.Column(sqlalchemy.Integer, sqlalchemy.ForeignKey("users.id"))
    product_id = sqlalchemy.Column(sqlalchemy.Integer)
    added_date = sqlalchemy.Column(sqlalchemy.DateTime, default=sqlalchemy.func.now())


    user = orm.relationship('User', back_populates='favorites')