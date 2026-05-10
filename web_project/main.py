from flask import Flask, render_template, request, redirect, url_for, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from data import db_session
from data.users import User
from data.orders import Order, OrderItem
from data.favorites import Favorite
from data.product_model import Product
from data.recipe_model import Recipe
from forms.user import LoginForm, RegisterForm
from config import Config
from datetime import datetime
import requests
import os
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = Config.SECRET_KEY

_db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "db", "project.db")
db_session.global_init(_db_path)
GEOCODER_API_KEY = Config.GEOCODER_API_KEY
STATIC_MAPS_API_KEY = Config.STATIC_MAPS_API_KEY
SEARCH_API_KEY = Config.SEARCH_API_KEY

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'landing'


@login_manager.user_loader
def load_user(user_id):
    db_sess = db_session.create_session()
    return db_sess.get(User, user_id)


def get_discount_info():
    weekday = datetime.now().weekday()
    discount_map = {
        0: {"category": "vegetables", "name": "Овощи", "discount": 20, "emoji": "🥕"},
        1: {"category": "herbs", "name": "Зелень и травы", "discount": 20, "emoji": "🌿"},
        2: {"category": "berries", "name": "Ягоды", "discount": 20, "emoji": "🍓"},
        3: {"category": "flowers", "name": "Цветы", "discount": 20, "emoji": "🌹"},
        4: {"category": "herbs", "name": "Зелень и травы", "discount": 20, "emoji": "🌿"},
        5: {"category": "all", "name": "Всё для сада", "discount": 15, "emoji": "🎉"},
        6: {"category": "berries", "name": "Ягоды и фрукты", "discount": 20, "emoji": "🍎"},
    }
    return discount_map.get(weekday, {"category": "all", "name": "Всё для сада", "discount": 0, "emoji": ""})


def calculate_discounted_price(product, discount_info):
    if discount_info["discount"] > 0 and (
            discount_info["category"] == "all" or discount_info["category"] == product.category):
        discounted_price = product.price * (100 - discount_info["discount"]) / 100
        return round(discounted_price, 0)
    return product.price


@app.route('/', methods=['GET', 'POST'])
def landing():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    login_form = LoginForm()
    register_form = RegisterForm()

    if login_form.validate_on_submit() and 'login_submit' in request.form:
        email = login_form.email.data
        password = login_form.password.data
        remember_me = login_form.remember_me.data

        db_sess = db_session.create_session()
        user = db_sess.query(User).filter(User.email == email).first()

        if user and user.check_password(password):
            login_user(user, remember=remember_me)
            return redirect(url_for('dashboard'))
        else:
            return render_template('landing.html',
                                   login_form=login_form,
                                   register_form=register_form,
                                   login_error="Неправильный логин или пароль")

    if register_form.validate_on_submit() and 'register_submit' in request.form:
        email = register_form.email.data
        name = register_form.name.data
        password = register_form.password.data

        db_sess = db_session.create_session()
        if db_sess.query(User).filter(User.email == email).first():
            return render_template('landing.html',
                                   login_form=login_form,
                                   register_form=register_form,
                                   register_error="Такой пользователь уже существует")

        user = User(name=name, email=email)
        user.set_password(password)
        db_sess.add(user)
        db_sess.commit()

        login_user(user)
        return redirect(url_for('dashboard'))

    return render_template('landing.html',
                           login_form=login_form,
                           register_form=register_form)


@app.route('/dashboard')
@login_required
def dashboard():
    cart_count = sum(session.get('cart', {}).values())
    return render_template('dashboard.html',
                           username=current_user.name,
                           cart_count=cart_count)


@app.route('/culinary')
@login_required
def culinary():
    search_query = request.args.get('search', '').strip()
    cart_count = sum(session.get('cart', {}).values())

    db_sess = db_session.create_session()
    all_recipes = db_sess.query(Recipe).all()

    if search_query:
        search_lower = search_query.lower()
        recipes = [r for r in all_recipes if search_lower in r.name.lower()]
    else:
        recipes = all_recipes


    recipes_dict = {}
    for recipe in recipes:
        r = recipe.to_dict()
        r['ingredients'] = recipe.get_ingredients_list()
        r['instructions'] = recipe.get_instructions_list()
        recipes_dict[recipe.id] = r

    return render_template('culinary.html',
                           username=current_user.name,
                           recipes=recipes_dict,
                           cart_count=cart_count,
                           search_query=search_query)


@app.route('/recipe/<int:recipe_id>')
@login_required
def recipe_detail(recipe_id):
    db_sess = db_session.create_session()
    recipe = db_sess.get(Recipe, recipe_id)

    if not recipe:
        return redirect(url_for('culinary'))

    recipe_dict = recipe.to_dict()
    recipe_dict['ingredients'] = recipe.get_ingredients_list()
    recipe_dict['instructions'] = recipe.get_instructions_list()

    cart_count = sum(session.get('cart', {}).values())
    return render_template('recipe_detail.html',
                           username=current_user.name,
                           recipe=recipe_dict,
                           recipe_id=recipe_id,
                           cart_count=cart_count)


@app.route('/gardening')
@login_required
def gardening():
    search_query = request.args.get('search', '').strip()
    cart_count = sum(session.get('cart', {}).values())

    db_sess = db_session.create_session()
    discount_info = get_discount_info()
    all_products = db_sess.query(Product).all()

    if search_query:
        search_lower = search_query.lower()
        products = [p for p in all_products if search_lower in p.name.lower()]
    else:
        products = all_products


    products_with_discount = {}
    for product in products:
        product_dict = product.to_dict()
        original_price = product.price
        discounted_price = calculate_discounted_price(product, discount_info)
        product_dict['original_price'] = original_price
        product_dict['discounted_price'] = discounted_price
        product_dict['has_discount'] = (discounted_price < original_price)
        product_dict['planting_months'] = product.get_planting_months_list()
        products_with_discount[product.id] = product_dict

    return render_template('gardening.html',
                           username=current_user.name,
                           products=products_with_discount,
                           cart_count=cart_count,
                           search_query=search_query,
                           discount_info=discount_info)


@app.route('/calendar')
@login_required
def calendar():
    selected_month = request.args.get('month', type=int, default=datetime.now().month)

    month_names = {
        1: "Январь", 2: "Февраль", 3: "Март", 4: "Апрель",
        5: "Май", 6: "Июнь", 7: "Июль", 8: "Август",
        9: "Сентябрь", 10: "Октябрь", 11: "Ноябрь", 12: "Декабрь"
    }

    db_sess = db_session.create_session()
    all_products = db_sess.query(Product).all()

    seasonal_products = {}
    for product in all_products:
        if selected_month in product.get_planting_months_list():
            product_dict = product.to_dict()
            product_dict['planting_months'] = product.get_planting_months_list()
            seasonal_products[product.id] = product_dict

    cart_count = sum(session.get('cart', {}).values())

    return render_template('calendar.html',
                           username=current_user.name,
                           cart_count=cart_count,
                           seasonal_products=seasonal_products,
                           current_month=selected_month,
                           month_names=month_names)


@app.route('/add_to_cart/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    quantity = int(request.form.get('quantity', 1))

    cart = session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)] += quantity
    else:
        cart[str(product_id)] = quantity

    session['cart'] = cart
    return redirect(request.referrer or url_for('gardening'))


@app.route('/update_cart', methods=['POST'])
@login_required
def update_cart():
    cart = session.get('cart', {})

    for product_id in list(cart.keys()):
        quantity_key = f'quantity_{product_id}'
        if quantity_key in request.form:
            new_quantity = int(request.form[quantity_key])
            if new_quantity <= 0:
                del cart[product_id]
            else:
                cart[product_id] = new_quantity

    session['cart'] = cart
    return redirect(url_for('view_cart'))


@app.route('/remove_from_cart/<int:product_id>', methods=['POST'])
@login_required
def remove_from_cart(product_id):
    cart = session.get('cart', {})

    if str(product_id) in cart:
        del cart[str(product_id)]

    session['cart'] = cart
    return redirect(url_for('view_cart'))


@app.route('/cart')
@login_required
def view_cart():
    cart = session.get('cart', {})
    cart_items = []
    total_price = 0

    db_sess = db_session.create_session()

    for product_id, quantity in cart.items():
        product = db_sess.get(Product, int(product_id))
        if product:
            item_total = product.price * quantity
            total_price += item_total
            cart_items.append({
                'id': product_id,
                'name': product.name,
                'price': product.price,
                'quantity': quantity,
                'total': item_total,
                'image': product.image
            })

    return render_template('cart.html',
                           cart_items=cart_items,
                           total_price=total_price,
                           cart_count=len(cart_items))


@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart = session.get('cart', {})

    if not cart:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        address = request.form.get('address')
        city = request.form.get('city')

        db_sess = db_session.create_session()


        total_price = 0
        cart_products = []
        for product_id, quantity in cart.items():
            product = db_sess.get(Product, int(product_id))
            if product:
                item_total = product.price * quantity
                total_price += item_total
                cart_products.append((product, quantity))


        delivery_days = random.randint(3, 10)


        order = Order(
            user_id=current_user.id,
            total_price=total_price,
            address=address,
            city=city,
            delivery_days=delivery_days,
            status='pending'
        )
        db_sess.add(order)
        db_sess.flush()


        for product, quantity in cart_products:
            order_item = OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                product_price=product.price,
                quantity=quantity
            )
            db_sess.add(order_item)

        db_sess.commit()


        session['cart'] = {}

        return render_template('order_success.html',
                               address=address,
                               city=city,
                               order_id=order.id,
                               delivery_days=delivery_days)

    return render_template('checkout.html')


@app.route('/orders')
@login_required
def orders():
    db_sess = db_session.create_session()
    user_orders = db_sess.query(Order).filter(Order.user_id == current_user.id).order_by(
        Order.created_date.desc()).all()
    cart_count = sum(session.get('cart', {}).values())

    return render_template('orders.html',
                           orders=user_orders,
                           cart_count=cart_count,
                           username=current_user.name)


@app.route('/orders/<int:order_id>')
@login_required
def order_detail(order_id):
    db_sess = db_session.create_session()
    order = db_sess.query(Order).filter(Order.id == order_id, Order.user_id == current_user.id).first()

    if not order:
        return redirect(url_for('orders'))

    cart_count = sum(session.get('cart', {}).values())

    return render_template('order_detail.html',
                           order=order,
                           cart_count=cart_count,
                           username=current_user.name)


@app.route('/add_to_favorites/<int:product_id>')
@login_required
def add_to_favorites(product_id):
    db_sess = db_session.create_session()

    existing = db_sess.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.product_id == product_id
    ).first()

    if not existing:
        favorite = Favorite(user_id=current_user.id, product_id=product_id)
        db_sess.add(favorite)
        db_sess.commit()

    return redirect(request.referrer or url_for('dashboard'))


@app.route('/remove_from_favorites/<int:product_id>')
@login_required
def remove_from_favorites(product_id):
    db_sess = db_session.create_session()
    favorite = db_sess.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.product_id == product_id
    ).first()

    if favorite:
        db_sess.delete(favorite)
        db_sess.commit()

    return redirect(request.referrer or url_for('favorites'))


@app.route('/favorites')
@login_required
def favorites():
    db_sess = db_session.create_session()
    favorite_items = db_sess.query(Favorite).filter(Favorite.user_id == current_user.id).all()

    products = []
    for fav in favorite_items:
        product = db_sess.get(Product, fav.product_id)
        if product:
            products.append(product.to_dict())

    cart_count = sum(session.get('cart', {}).values())

    return render_template('favorites.html',
                           products=products,
                           cart_count=cart_count,
                           username=current_user.name)


def find_nearby_places(lon, lat, search_text):
    places = []
    search_url = "https://search-maps.yandex.ru/v1/"
    search_params = {
        "apikey": SEARCH_API_KEY,
        "text": search_text,
        "lang": "ru_RU",
        "ll": f"{lon},{lat}",
        "type": "biz",
        "results": 5
    }

    try:
        response = requests.get(search_url, params=search_params)
        if response.status_code == 200:
            data = response.json()
            if "features" in data:
                for place in data["features"]:
                    props = place.get("properties", {}).get("CompanyMetaData", {})
                    places.append({
                        "name": props.get("name", "Без названия"),
                        "address": props.get("address", "Адрес не указан")
                    })
    except Exception as e:
        print(f"Ошибка поиска {search_text}: {e}")

    return places


def generate_map_file(lon, lat):
    map_params = {
        "apikey": STATIC_MAPS_API_KEY,
        "ll": f"{lon},{lat}",
        "z": 16,
        "size": "600,400",
        "pt": f"{lon},{lat},pm2rdm"
    }

    map_url = "https://static-maps.yandex.ru/v1"
    try:
        response = requests.get(map_url, params=map_params)
        if response.status_code == 200:
            file_path = os.path.join("static", "temp_map.png")
            with open(file_path, "wb") as f:
                f.write(response.content)
            return True
    except Exception as e:
        print(f"Ошибка генерации карты: {e}")

    return False


@app.route('/map_search', methods=['GET', 'POST'])
@login_required
def map_search():
    search_query = ''
    address_found = None
    shops = []
    cafes = []
    error = None
    map_exists = False
    cart_count = sum(session.get('cart', {}).values())
    old_map = os.path.join("static", "temp_map.png")
    if os.path.exists(old_map):
        os.remove(old_map)

    if request.method == 'POST':
        search_query = request.form.get('address', '').strip()

        if not search_query:
            error = "Введите адрес"
        else:
            geocoder_url = "http://geocode-maps.yandex.ru/1.x/"
            geocoder_params = {
                "apikey": GEOCODER_API_KEY,
                "geocode": search_query,
                "format": "json"
            }

            try:
                geo_response = requests.get(geocoder_url, params=geocoder_params)
                if geo_response.status_code == 200:
                    geo_json = geo_response.json()

                    feature_members = geo_json["response"]["GeoObjectCollection"]["featureMember"]
                    if not feature_members:
                        error = "Адрес не найден"
                    else:
                        toponym = feature_members[0]["GeoObject"]
                        address_found = toponym["metaDataProperty"]["GeocoderMetaData"]["text"]
                        pos = toponym["Point"]["pos"]
                        lon, lat = pos.split()
                        shops = find_nearby_places(lon, lat, "магазин семян")
                        cafes = find_nearby_places(lon, lat, "кафе ресторан")
                        map_exists = generate_map_file(lon, lat)
                else:
                    error = f"Ошибка геокодера: {geo_response.status_code}"

            except Exception as e:
                error = f"Ошибка при запросе к API: {str(e)}"

    return render_template('map_search.html',
                           username=current_user.name,
                           cart_count=cart_count,
                           search_query=search_query,
                           address_found=address_found,
                           shops=shops,
                           cafes=cafes,
                           map_exists=map_exists,
                           error=error)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('landing'))


def main():
    app.run(port=5000, host='0.0.0.0', debug=True)


if __name__ == '__main__':
    main()