from flask import Flask, render_template, request, redirect, url_for, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from data import db_session
from data.users import User

app = Flask(__name__)
app.config['SECRET_KEY'] = 'yandexlyceum_secret_key'


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'landing'


@login_manager.user_loader
def load_user(user_id):
    db_sess = db_session.create_session()
    return db_sess.get(User, user_id)


PRODUCTS = {
    1: {"name": "Семена помидоров", "price": 100, "description": "Сладкие, урожайные помидоры черри",
        "image": "tomato.jpg"},
    2: {"name": "Семена огурцов", "price": 130, "description": "Хрустящие, сочные огурцы для салатов",
        "image": "cucumber.jpg"},
    3: {"name": "Семена роз", "price": 200, "description": "Красивые, ароматные розы для сада", "image": "rose.jpg"},
    4: {"name": "Семена базилика", "price": 110, "description": "Ароматная зелень для блюд", "image": "basil.jpg"},
    5: {"name": "Семена клубники", "price": 280, "description": "Сладкая ягода для десертов",
        "image": "strawberry.jpg"},
}

RECIPES = {
    1: {
        "name": "Борщ",
        "description": "Традиционный украинский суп со свеклой",
        "cooking_time": 90,
        "image": "borsch.jpg",
        "ingredients": [
            "Свекла - 2 шт",
            "Капуста - 300 г",
            "Картофель - 4 шт",
            "Морковь - 1 шт",
            "Лук - 1 шт",
            "Томатная паста - 2 ст. ложки",
            "Мясо (говядина) - 500 г",
            "Соль, перец, лавровый лист - по вкусу"
        ],
        "instructions": [
            "Сварить бульон из мяса (1.5-2 часа)",
            "Нарезать свеклу соломкой и потушить с томатной пастой",
            "Нарезать картофель кубиками, капусту - соломкой",
            "Добавить в бульон картофель и капусту, варить 15 минут",
            "Добавить зажарку из лука и моркови",
            "Добавить тушеную свеклу, варить еще 10 минут",
            "Посолить, поперчить, добавить лавровый лист",
            "Подавать со сметаной и зеленью"
        ]
    },
    2: {
        "name": "Пельмени",
        "description": "Домашние пельмени с мясом",
        "cooking_time": 60,
        "image": "dumplings.jpg",
        "ingredients": [
            "Мука - 500 г",
            "Яйцо - 1 шт",
            "Вода - 200 мл",
            "Соль - 1 ч. ложка",
            "Фарш (свинина+говядина) - 500 г",
            "Лук - 2 шт",
            "Перец черный - по вкусу"
        ],
        "instructions": [
            "Замесить тесто из муки, яйца, воды и соли",
            "Дать тесту отдохнуть 30 минут",
            "Смешать фарш с мелко нарезанным луком и перцем",
            "Раскатать тесто тонким слоем",
            "Вырезать кружочки, положить начинку",
            "Слепить пельмени",
            "Варить в кипящей подсоленной воде 5-7 минут после всплытия",
            "Подавать со сметаной или маслом"
        ]
    },
    3: {
        "name": "Цезарь",
        "description": "Классический салат с курицей",
        "cooking_time": 20,
        "image": "caesar.jpg",
        "ingredients": [
            "Куриное филе - 300 г",
            "Салат Романо - 1 пучок",
            "Помидоры черри - 200 г",
            "Сыр пармезан - 100 г",
            "Сухарики - 100 г",
            "Соус Цезарь - 100 мл"
        ],
        "instructions": [
            "Куриное филе обжарить до золотистой корочки",
            "Нарезать курицу полосками",
            "Порвать салат руками на крупные куски",
            "Помидоры разрезать пополам",
            "Сыр натереть на крупной терке",
            "Смешать все ингредиенты в большой миске",
            "Добавить соус и перемешать",
            "Посыпать сухариками перед подачей"
        ]
    },
    4: {
        "name": "Пицца Маргарита",
        "description": "Итальянская пицца с томатами и сыром",
        "cooking_time": 40,
        "image": "pizza.jpg",
        "ingredients": [
            "Мука - 300 г",
            "Дрожжи - 5 г",
            "Вода - 150 мл",
            "Соль - 1 ч. ложка",
            "Сахар - 1 ч. ложка",
            "Оливковое масло - 2 ст. ложки",
            "Томатный соус - 100 г",
            "Моцарелла - 200 г",
            "Помидоры - 2 шт",
            "Базилик - по вкусу"
        ],
        "instructions": [
            "Приготовить тесто: смешать муку, дрожжи, соль, сахар",
            "Добавить воду и масло, замесить тесто",
            "Оставить тесто на 1 час в теплом месте",
            "Раскатать тесто в круглую лепешку",
            "Смазать томатным соусом",
            "Выложить нарезанную моцареллу и помидоры",
            "Выпекать при 220°C 15-20 минут",
            "Украсить листьями базилика перед подачей"
        ]
    },
}


@app.route('/', methods=['GET', 'POST'])
def landing():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST' and 'login_submit' in request.form:
        email = request.form.get('email')
        password = request.form.get('password')
        remember_me = 'remember_me' in request.form

        db_sess = db_session.create_session()
        user = db_sess.query(User).filter(User.email == email).first()

        if user and user.check_password(password):
            login_user(user, remember=remember_me)
            return redirect(url_for('dashboard'))
        else:
            return render_template('landing.html',
                                   login_error="Неправильный логин или пароль")

    if request.method == 'POST' and 'register_submit' in request.form:
        email = request.form.get('email')
        name = request.form.get('name')
        password = request.form.get('password')
        password_again = request.form.get('password_again')

        if password != password_again:
            return render_template('landing.html',
                                   register_error="Пароли не совпадают")

        db_sess = db_session.create_session()
        if db_sess.query(User).filter(User.email == email).first():
            return render_template('landing.html',
                                   register_error="Такой пользователь уже существует")

        user = User(name=name, email=email)
        user.set_password(password)
        db_sess.add(user)
        db_sess.commit()

        login_user(user)
        return redirect(url_for('dashboard'))

    return render_template('landing.html')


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
    cart_count = sum(session.get('cart', {}).values())
    return render_template('culinary.html',
                           username=current_user.name,
                           recipes=RECIPES,
                           cart_count=cart_count)


@app.route('/recipe/<int:recipe_id>')
@login_required
def recipe_detail(recipe_id):
    """Страница с подробным рецептом"""
    recipe = RECIPES.get(recipe_id)
    if not recipe:
        return redirect(url_for('culinary'))

    cart_count = sum(session.get('cart', {}).values())
    return render_template('recipe_detail.html',
                           username=current_user.name,
                           recipe=recipe,
                           recipe_id=recipe_id,
                           cart_count=cart_count)


@app.route('/gardening')
@login_required
def gardening():
    cart_count = sum(session.get('cart', {}).values())
    return render_template('gardening.html',
                           username=current_user.name,
                           products=PRODUCTS,
                           cart_count=cart_count)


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
    return redirect(url_for('gardening'))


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

    for product_id, quantity in cart.items():
        product = PRODUCTS.get(int(product_id))
        if product:
            item_total = product['price'] * quantity
            total_price += item_total
            cart_items.append({
                'id': product_id,
                'name': product['name'],
                'price': product['price'],
                'quantity': quantity,
                'total': item_total,
                'image': product['image']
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

        session['cart'] = {}

        return render_template('order_success.html',
                               address=address,
                               city=city)

    return render_template('checkout.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('landing'))


def main():
    db_session.global_init("db/project.db")
    app.run(port=5000, host='127.0.0.1', debug=True)


if __name__ == '__main__':
    main()
