import sqlalchemy
from sqlalchemy import orm
from .db_session import SqlAlchemyBase
from datetime import datetime, timedelta


class Order(SqlAlchemyBase):
    __tablename__ = 'orders'

    id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True, autoincrement=True)
    user_id = sqlalchemy.Column(sqlalchemy.Integer, sqlalchemy.ForeignKey("users.id"))
    created_date = sqlalchemy.Column(sqlalchemy.DateTime, default=datetime.now)
    status = sqlalchemy.Column(sqlalchemy.String, default="pending")
    total_price = sqlalchemy.Column(sqlalchemy.Integer)
    address = sqlalchemy.Column(sqlalchemy.String)
    city = sqlalchemy.Column(sqlalchemy.String)
    delivery_days = sqlalchemy.Column(sqlalchemy.Integer)


    user = orm.relationship('User', back_populates='orders')

    def get_delivery_date(self):
        if self.delivery_days:
            return self.created_date + timedelta(days=self.delivery_days)
        return None

    def get_status_name(self):
        statuses = {
            'pending': '🕐 Ожидает обработки',
            'shipped': '🚚 В пути',
            'delivered': '✅ Доставлен'
        }
        return statuses.get(self.status, self.status)


class OrderItem(SqlAlchemyBase):
    __tablename__ = 'order_items'

    id = sqlalchemy.Column(sqlalchemy.Integer, primary_key=True, autoincrement=True)
    order_id = sqlalchemy.Column(sqlalchemy.Integer, sqlalchemy.ForeignKey("orders.id"))
    product_id = sqlalchemy.Column(sqlalchemy.Integer)
    product_name = sqlalchemy.Column(sqlalchemy.String)
    product_price = sqlalchemy.Column(sqlalchemy.Integer)
    quantity = sqlalchemy.Column(sqlalchemy.Integer)


    order = orm.relationship('Order', back_populates='items')



Order.items = orm.relationship('OrderItem', back_populates='order', cascade='all, delete-orphan')