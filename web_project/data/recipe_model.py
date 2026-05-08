import sqlalchemy
from .db_session import SqlAlchemyBase
from sqlalchemy_serializer import SerializerMixin


class Recipe(SqlAlchemyBase, SerializerMixin):
    __tablename__ = 'recipes'

    id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True, autoincrement=True)
    name = sqlalchemy.Column(sqlalchemy.String, nullable=False)
    cooking_time = sqlalchemy.Column(sqlalchemy.Integer, nullable=False)
    image = sqlalchemy.Column(sqlalchemy.String, nullable=True)
    ingredients = sqlalchemy.Column(sqlalchemy.String, nullable=True)
    instructions = sqlalchemy.Column(sqlalchemy.String, nullable=True)

    def get_ingredients_list(self):
        import json
        if self.ingredients:
            return json.loads(self.ingredients)
        return []

    def get_instructions_list(self):
        import json
        if self.instructions:
            return json.loads(self.instructions)
        return []