from flask import Flask, render_template, request, redirect, url_for, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from data import db_session
from data.users import User
import requests
import os


app = Flask(__name__)
app.config['SECRET_KEY'] = 'yandexlyceum_secret_key'
GEOCODER_API_KEY = "8013b162-6b42-4997-9691-77b7074026e0"
STATIC_MAPS_API_KEY = "f3a0fe3a-b07e-4840-a1da-06f18b2ddf13"
SEARCH_API_KEY = "dda3ddba-c9ea-4ead-9010-f43fbc15c6e3"


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'landing'


@login_manager.user_loader
def load_user(user_id):
    db_sess = db_session.create_session()
    return db_sess.get(User, user_id)


PRODUCTS = {
    1: {"name": "Семена помидоров", "price": 100, "description": "Сладкие, урожайные помидоры черри", "image": "tomato.jpg"},
    2: {"name": "Семена огурцов", "price": 130, "description": "Хрустящие, сочные огурцы для салатов", "image": "cucumber.jpg"},
    3: {"name": "Семена роз", "price": 200, "description": "Красивые, ароматные розы для сада", "image": "rose.png"},
    4: {"name": "Семена базилика", "price": 110, "description": "Ароматная зелень для блюд", "image": "basil.png"},
    5: {"name": "Семена клубники", "price": 280, "description": "Сладкая ягода для десертов", "image": "strawberry.jpg"},
    6: {"name": "Семена перца сладкого", "price": 120, "description": "Крупный, сочный перец для салатов", "image": "pepper.png"},
    7: {"name": "Семена баклажанов", "price": 140, "description": "Нежные баклажаны для рагу и запекания", "image": "eggplant.jpg"},
    8: {"name": "Семена моркови", "price": 90, "description": "Сладкая хрустящая морковь", "image": "carrot.jpg"},
    9: {"name": "Семена свеклы", "price": 95, "description": "Бордовая сладкая свекла для борща", "image": "beetroot.jpg"},
    10: {"name": "Семена лука", "price": 85, "description": "Золотистый репчатый лук", "image": "onion.jpg"},
    11: {"name": "Семена чеснока", "price": 150, "description": "Острый ароматный чеснок", "image": "garlic.jpg"},
    12: {"name": "Семена укропа", "price": 70, "description": "Пряная зелень для любых блюд", "image": "dill.jpg"},
    13: {"name": "Семена петрушки", "price": 70, "description": "Свежая петрушка для салатов и супов", "image": "parsley.jpg"},
    14: {"name": "Семена кинзы", "price": 80, "description": "Ароматная кинза для грузинской кухни", "image": "cilantro.png"},
    15: {"name": "Семена мяты", "price": 100, "description": "Освежающая мята для чая и десертов", "image": "mint.jpg"},
    16: {"name": "Семена мелиссы", "price": 110, "description": "Лимонный аромат для успокаивающего чая", "image": "melissa.jpg"},
    17: {"name": "Семена розмарина", "price": 130, "description": "Пряный розмарин для мяса", "image": "rosemary.jpg"},
    18: {"name": "Семена тимьяна", "price": 120, "description": "Душистый тимьян к рыбе и мясу", "image": "thyme.jpg"},
    19: {"name": "Семена шалфея", "price": 115, "description": "Лекарственный шалфей для чая", "image": "sage.jpg"},
    20: {"name": "Семена лаванды", "price": 180, "description": "Красивая лаванда для сада и ароматерапии", "image": "lavender.jpg"},
    21: {"name": "Семена подсолнуха", "price": 90, "description": "Декоративный подсолнух и вкусные семечки", "image": "sunflower.jpg"},
    22: {"name": "Семена бархатцев", "price": 80, "description": "Яркие цветы для украшения сада", "image": "marigold.jpg"},
    23: {"name": "Семена астр", "price": 100, "description": "Пышные астры разных оттенков", "image": "aster.jpg"},
    24: {"name": "Семена тюльпанов", "price": 250, "description": "Весенние тюльпаны для клумбы", "image": "tulip.jpg"},
    25: {"name": "Семена нарциссов", "price": 230, "description": "Нежные нарциссы с приятным ароматом", "image": "daffodil.jpg"},
    26: {"name": "Семена пионов", "price": 300, "description": "Роскошные пионы для сада", "image": "peony.jpg"},
    27: {"name": "Семена малины", "price": 260, "description": "Сладкая ароматная малина", "image": "raspberry.jpg"},
    28: {"name": "Семена смородины", "price": 240, "description": "Черная смородина для варенья", "image": "currant.jpg"},
    29: {"name": "Семена крыжовника", "price": 230, "description": "Кисло-сладкий крыжовник", "image": "gooseberry.jpg"},
    30: {"name": "Семена жимолости", "price": 220, "description": "Полезная ягода с витаминами", "image": "honeysuckle.jpg"},
    31: {"name": "Семена кабачков", "price": 110, "description": "Нежные кабачки для икры", "image": "zucchini.jpg"},
    32: {"name": "Семена тыквы", "price": 130, "description": "Сладкая тыква для каш и запекания", "image": "pumpkin.jpg"},
    33: {"name": "Семена редиса", "price": 80, "description": "Острый хрустящий редис", "image": "radish.jpg"},
    34: {"name": "Семена салата", "price": 75, "description": "Нежная зелень для салатов", "image": "lettuce.jpg"},
    35: {"name": "Семена шпината", "price": 95, "description": "Полезный шпинат с железом", "image": "spinach.jpg"},
}

RECIPES = {
    1: {
        "name": "Борщ",
        "cooking_time": 90,
        "image": "borsch.jpg",
        "ingredients": ["Свекла - 2 шт", "Капуста - 300 г", "Картофель - 4 шт", "Морковь - 1 шт", "Лук - 1 шт", "Томатная паста - 2 ст. ложки", "Мясо говядина - 500 г", "Соль, перец, лавровый лист"],
        "instructions": ["Сварить бульон из мяса (1.5-2 часа)", "Нарезать свеклу соломкой и потушить с томатной пастой", "Нарезать картофель кубиками, капусту - соломкой", "Добавить в бульон картофель и капусту, варить 15 минут", "Добавить зажарку из лука и моркови", "Добавить тушеную свеклу, варить еще 10 минут", "Посолить, поперчить, добавить лавровый лист", "Подавать со сметаной и зеленью"]
    },
    2: {
        "name": "Пельмени",
        "cooking_time": 60,
        "image": "dumplings.jpg",
        "ingredients": ["Мука - 500 г", "Яйцо - 1 шт", "Вода - 200 мл", "Соль - 1 ч. ложка", "Фарш свинина+говядина - 500 г", "Лук - 2 шт", "Перец черный"],
        "instructions": ["Замесить тесто", "Дать тесту отдохнуть 30 минут", "Смешать фарш с луком и перцем", "Раскатать тесто тонким слоем", "Вырезать кружочки, положить начинку", "Слепить пельмени", "Варить в кипящей воде 5-7 минут", "Подавать со сметаной"]
    },
    3: {
        "name": "Цезарь",
        "cooking_time": 20,
        "image": "caesar.jpg",
        "ingredients": ["Куриное филе - 300 г", "Салат Романо - 1 пучок", "Помидоры черри - 200 г", "Сыр пармезан - 100 г", "Сухарики - 100 г", "Соус Цезарь - 100 мл"],
        "instructions": ["Куриное филе обжарить", "Нарезать курицу полосками", "Порвать салат руками", "Помидоры разрезать пополам", "Сыр натереть", "Смешать все ингредиенты", "Добавить соус", "Посыпать сухариками"]
    },
    4: {
        "name": "Пицца Маргарита",
        "cooking_time": 40,
        "image": "pizza.jpg",
        "ingredients": ["Мука - 300 г", "Дрожжи - 5 г", "Вода - 150 мл", "Соль, сахар", "Моцарелла - 200 г", "Помидоры - 2 шт", "Базилик", "Томатный соус"],
        "instructions": ["Приготовить тесто", "Оставить тесто на 1 час", "Раскатать тесто", "Смазать томатным соусом", "Выложить моцареллу и помидоры", "Выпекать при 220°C 15-20 минут", "Украсить базиликом"]
    },
    5: {
        "name": "Оливье",
        "cooking_time": 45,
        "image": "olivier.jpg",
        "ingredients": ["Картофель - 4 шт", "Морковь - 2 шт", "Яйца - 4 шт", "Колбаса вареная - 300 г", "Огурцы соленые - 3 шт", "Горошек консервированный - 1 банка", "Майонез - 200 г"],
        "instructions": ["Отварить картофель и морковь", "Отварить яйца", "Нарезать все кубиками", "Добавить горошек", "Заправить майонезом", "Перемешать", "Посолить по вкусу", "Дать настояться 1 час"]
    },
    6: {
        "name": "Суп Харчо",
        "cooking_time": 60,
        "image": "kharcho.jpg",
        "ingredients": ["Говядина - 500 г", "Рис - 100 г", "Грецкие орехи - 50 г", "Ткемали - 2 ст. ложки", "Лук - 2 шт", "Чеснок - 3 зубчика", "Хмели-сунели", "Зелень"],
        "instructions": ["Сварить бульон", "Добавить рис", "Обжарить лук", "Добавить ткемали и орехи", "Добавить в суп", "Варить 15 минут", "Добавить чеснок и специи", "Подавать с зеленью"]
    },
    7: {
        "name": "Плов",
        "cooking_time": 90,
        "image": "plov.jpg",
        "ingredients": ["Баранина - 500 г", "Рис - 500 г", "Морковь - 3 шт", "Лук - 2 шт", "Чеснок - 1 головка", "Зира", "Барбарис", "Масло растительное"],
        "instructions": ["Обжарить мясо до корочки", "Добавить лук, затем морковь", "Залить водой, тушить 40 минут", "Добавить рис, разровнять", "Добавить чеснок и специи", "Залить кипятком на 1 см выше риса", "Тушить на медленном огне 30 минут", "Перемешать перед подачей"]
    },
    8: {
        "name": "Лагман",
        "cooking_time": 120,
        "image": "lagman.jpg",
        "ingredients": ["Говядина - 500 г", "Лапша домашняя - 400 г", "Перец болгарский - 2 шт", "Морковь - 2 шт", "Лук - 2 шт", "Редис дайкон - 1 шт", "Чеснок", "Зелень"],
        "instructions": ["Обжарить мясо", "Добавить овощи", "Залить водой, тушить 1 час", "Отдельно сварить лапшу", "В тарелку класть лапшу", "Залить соусом с мясом и овощами", "Посыпать зеленью и чесноком", "Подавать с лепешкой"]
    },
    9: {
        "name": "Манты",
        "cooking_time": 90,
        "image": "manti.png",
        "ingredients": ["Мука - 500 г", "Вода - 200 мл", "Яйцо - 1 шт", "Фарш бараний - 500 г", "Лук - 3 шт", "Тыква - 200 г", "Соль, перец", "Масло сливочное"],
        "instructions": ["Замесить тесто", "Раскатать тонко", "Нарезать квадраты 10х10 см", "Смешать фарш с луком и тыквой", "Выложить начинку на квадраты", "Слепить манты", "Варить на пару 40 минут", "Подавать со сметаной"]
    },
    10: {
        "name": "Шашлык",
        "cooking_time": 180,
        "image": "shashlik.jpg",
        "ingredients": ["Свинина шея - 1.5 кг", "Лук - 5 шт", "Уксус - 3 ст. ложки", "Вода - 500 мл", "Соль, перец", "Специи для шашлыка", "Лаваш", "Помидоры"],
        "instructions": ["Нарезать мясо кусками", "Добавить лук кольцами", "Смешать уксус с водой", "Залить маринадом", "Оставить на 3-6 часов", "Нанизать на шампуры", "Жарить на углях 15-20 минут", "Подавать с лавашом и овощами"]
    },
    11: {
        "name": "Куриные крылышки BBQ",
        "cooking_time": 50,
        "image": "wings.jpg",
        "ingredients": ["Куриные крылья - 1 кг", "Соус BBQ - 200 мл", "Мед - 2 ст. ложки", "Чеснок - 3 зубчика", "Соевый соус - 50 мл", "Паприка", "Соль, перец"],
        "instructions": ["Смешать маринад", "Замариновать крылья на 1 час", "Разогреть духовку до 200°C", "Выложить крылья на противень", "Запекать 25 минут", "Перевернуть и запекать еще 15 минут", "Подавать горячими", "С овощами"]
    },
    12: {
        "name": "Лосось в сливочном соусе",
        "cooking_time": 25,
        "image": "salmon.jpg",
        "ingredients": ["Лосось - 4 стейка", "Сливки 20% - 200 мл", "Лимон - 1 шт", "Укроп", "Соль, перец", "Чеснок - 2 зубчика"],
        "instructions": ["Обжарить лосось 3 минуты с каждой стороны", "Вынуть рыбу", "В сковороду добавить сливки, чеснок, сок лимона", "Проварить соус 3 минуты", "Вернуть рыбу в соус", "Тушить 5 минут", "Посыпать укропом", "Подавать с рисом"]
    },
    13: {
        "name": "Паста Карбонара",
        "cooking_time": 20,
        "image": "carbonara.jpg",
        "ingredients": ["Спагетти - 400 г", "Бекон - 200 г", "Яйца - 4 шт", "Пармезан - 100 г", "Чеснок - 2 зубчика", "Сливки - 100 мл", "Соль, перец"],
        "instructions": ["Сварить спагетти", "Обжарить бекон с чесноком", "Смешать яйца, сливки и пармезан", "Слить пасту, добавить к бекону", "Выключить огонь, добавить яичную смесь", "Перемешать", "Посыпать пармезаном", "Подавать сразу"]
    },
    14: {
        "name": "Ризотто с грибами",
        "cooking_time": 35,
        "image": "risotto.jpg",
        "ingredients": ["Рис арборио - 300 г", "Шампиньоны - 300 г", "Лук - 1 шт", "Бульон - 1 л", "Пармезан - 100 г", "Белое вино - 100 мл", "Чеснок"],
        "instructions": ["Обжарить лук и чеснок", "Добавить рис, обжарить 2 минуты", "Добавить вино, выпарить", "Постепенно добавлять бульон", "Обжарить грибы отдельно", "Через 18 минут добавить грибы", "Добавить пармезан, перемешать", "Подавать горячим"]
    },
    15: {
        "name": "Тыквенный суп-пюре",
        "cooking_time": 40,
        "image": "pumpkin_soup.jpg",
        "ingredients": ["Тыква - 500 г", "Морковь - 1 шт", "Лук - 1 шт", "Сливки - 150 мл", "Имбирь - 1 см", "Мускатный орех", "Соль, перец"],
        "instructions": ["Нарезать овощи", "Обжарить лук и морковь", "Добавить тыкву и имбирь", "Залить бульоном, варить 20 минут", "Измельчить блендером", "Добавить сливки", "Прогреть 3 минуты", "Посыпать мускатным орехом"]
    },
    16: {
        "name": "Сырный суп",
        "cooking_time": 30,
        "image": "cheese_soup.jpg",
        "ingredients": ["Картофель - 4 шт", "Морковь - 1 шт", "Лук - 1 шт", "Плавленый сыр - 200 г", "Курица - 300 г", "Зелень"],
        "instructions": ["Сварить курицу", "Добавить нарезанный картофель", "Обжарить лук и морковь", "Добавить в суп", "Растворить плавленый сыр", "Варить 10 минут", "Посолить, поперчить", "Подавать с сухариками"]
    },
    17: {
        "name": "Блины",
        "cooking_time": 30,
        "image": "pancakes.jpg",
        "ingredients": ["Мука - 300 г", "Молоко - 500 мл", "Яйца - 2 шт", "Сахар - 2 ст. ложки", "Масло растительное", "Сода - 0.5 ч. ложки"],
        "instructions": ["Смешать яйца и сахар", "Добавить молоко и муку", "Добавить соду", "Добавить масло", "Жарить на сковороде", "Переворачивать", "Подавать со сметаной", "Или вареньем"]
    },
    18: {
        "name": "Сырники",
        "cooking_time": 25,
        "image": "syrniki.jpg",
        "ingredients": ["Творог - 500 г", "Яйца - 2 шт", "Мука - 100 г", "Сахар - 4 ст. ложки", "Ванильный сахар", "Сметана для подачи"],
        "instructions": ["Смешать творог с яйцами", "Добавить муку и сахар", "Сформировать лепёшки", "Обвалять в муке", "Жарить на сковороде", "До золотистой корочки", "Подавать со сметаной", "И вареньем"]
    },
    19: {
        "name": "Чизкейк",
        "cooking_time": 180,
        "image": "cheesecake.jpg",
        "ingredients": ["Печенье - 200 г", "Масло сливочное - 100 г", "Сливочный сыр - 600 г", "Сахар - 150 г", "Яйца - 3 шт", "Сливки - 100 мл"],
        "instructions": ["Измельчить печенье", "Смешать с маслом", "Утрамбовать в форму", "Взбить сыр с сахаром", "Добавить яйца", "Добавить сливки", "Вылить на основу", "Выпекать 1 час при 160°C"]
    },
    20: {
        "name": "Наполеон",
        "cooking_time": 120,
        "image": "napoleon.jpg",
        "ingredients": ["Мука - 500 г", "Маргарин - 400 г", "Вода - 150 мл", "Соль", "Сгущенка вареная - 1 банка", "Масло сливочное - 200 г"],
        "instructions": ["Замесить тесто", "Раскатать тонкие коржи", "Испечь 8-10 коржей", "Приготовить крем", "Промазать коржи", "Дать пропитаться ночь", "Посыпать крошкой", "Подавать к чаю"]
    },
    21: {
        "name": "Морковный торт",
        "cooking_time": 60,
        "image": "carrot_cake.jpg",
        "ingredients": ["Морковь - 300 г", "Мука - 200 г", "Сахар - 150 г", "Яйца - 3 шт", "Масло растительное", "Орехи", "Сливочный сыр для крема"],
        "instructions": ["Натереть морковь", "Взбить яйца с сахаром", "Добавить муку и масло", "Добавить морковь и орехи", "Выпекать 40 минут", "Остудить", "Приготовить крем", "Смазать коржи"]
    },
    22: {
        "name": "Греческий салат",
        "cooking_time": 15,
        "image": "greek_salad.jpg",
        "ingredients": ["Огурцы - 2 шт", "Помидоры - 3 шт", "Перец болгарский - 1 шт", "Фета - 200 г", "Маслины - 100 г", "Лук красный", "Оливковое масло"],
        "instructions": ["Нарезать огурцы", "Нарезать помидоры", "Нарезать перец", "Нарезать лук", "Добавить маслины", "Покрошить фету", "Заправить маслом", "Посыпать орегано"]
    },
    23: {
        "name": "Сельдь под шубой",
        "cooking_time": 60,
        "image": "shuba.jpg",
        "ingredients": ["Сельдь слабосоленая - 1 шт", "Свекла - 2 шт", "Морковь - 2 шт", "Картофель - 3 шт", "Лук - 1 шт", "Майонез"],
        "instructions": ["Отварить овощи", "Натереть на терке", "Нарезать сельдь и лук", "Выкладывать слоями", "Каждый слой промазывать майонезом", "Картофель, сельдь, лук", "Морковь, свекла", "Дать пропитаться"]
    },
    24: {
        "name": "Запеченная курица с картошкой",
        "cooking_time": 80,
        "image": "roast_chicken.jpg",
        "ingredients": ["Курица - 1 шт", "Картофель - 1 кг", "Специи для курицы", "Чеснок - 5 зубчиков", "Масло растительное", "Соль, перец"],
        "instructions": ["Натереть курицу специями", "Нарезать картофель", "Положить курицу в рукав", "Картофель вокруг", "Запекать 1 час при 200°C", "Разрезать рукав", "Запекать еще 15 минут", "Подавать горячей"]
    },
    25: {
        "name": "Котлеты по-киевски",
        "cooking_time": 45,
        "image": "kiev_cutlets.png",
        "ingredients": ["Куриное филе - 500 г", "Масло сливочное - 150 г", "Яйца - 2 шт", "Панировочные сухари", "Мука", "Соль, перец"],
        "instructions": ["Отбить филе", "Внутрь положить масло", "Свернуть рулетиком", "Обвалять в муке, яйце, сухарях", "Жарить во фритюре 5 минут", "Довести в духовке 10 минут", "Подавать с картофелем фри", "С маслом внутри"]
    },
    26: {
        "name": "Голубцы",
        "cooking_time": 90,
        "image": "golubtsy.jpg",
        "ingredients": ["Капуста - 1 кочан", "Фарш - 500 г", "Рис - 100 г", "Лук - 2 шт", "Морковь - 1 шт", "Томатная паста", "Сметана"],
        "instructions": ["Отварить капустные листья", "Смешать фарш с рисом и луком", "Завернуть начинку в листья", "Обжарить голубцы", "Сложить в кастрюлю", "Залить соусом из томата и сметаны", "Тушить 40 минут", "Подавать со сметаной"]
    },
    27: {
        "name": "Ленивые вареники",
        "cooking_time": 25,
        "image": "lazy_vareniki.jpg",
        "ingredients": ["Творог - 500 г", "Яйца - 2 шт", "Мука - 150 г", "Сахар - 3 ст. ложки", "Соль", "Сметана для подачи"],
        "instructions": ["Смешать творог с яйцами", "Добавить муку и сахар", "Замесить тесто", "Раскатать колбаской", "Нарезать кусочками", "Варить в воде 3-4 минуты", "После всплытия достать", "Подавать со сметаной"]
    },
    28: {
        "name": "Жаркое по-домашнему",
        "cooking_time": 70,
        "image": "stew.jpg",
        "ingredients": ["Свинина - 500 г", "Картофель - 600 г", "Лук - 2 шт", "Морковь - 1 шт", "Томатная паста", "Чеснок", "Лавровый лист"],
        "instructions": ["Обжарить мясо", "Добавить лук и морковь", "Добавить картофель крупными кусками", "Залить водой", "Добавить томатную пасту", "Тушить 40 минут", "Добавить чеснок и лавровый лист", "Подавать с зеленью"]
    },
    29: {
        "name": "Окрошка",
        "cooking_time": 20,
        "image": "okroshka.jpg",
        "ingredients": ["Кефир - 1.5 л", "Вода - 500 мл", "Картофель - 3 шт", "Яйца - 4 шт", "Редис - 200 г", "Огурец - 2 шт", "Колбаса вареная - 300 г", "Зелень"],
        "instructions": ["Отварить картофель и яйца", "Нарезать все кубиками", "Смешать в кастрюле", "Смешать кефир с водой", "Залить овощи и колбасу", "Добавить соль", "Добавить зелень", "Подавать холодной"]
    },
    30: {
        "name": "Мимоза салат",
        "cooking_time": 50,
        "image": "mimosa.jpg",
        "ingredients": ["Консервы рыбные - 1 банка", "Картофель - 3 шт", "Морковь - 2 шт", "Яйца - 4 шт", "Лук - 1 шт", "Майонез"],
        "instructions": ["Отварить овощи и яйца", "Натереть на терке", "Выкладывать слоями", "Рыба, лук, майонез", "Картофель, майонез", "Морковь, майонез", "Белки, майонез", "Желтки сверху"]
    },
    31: {
        "name": "Фалафель",
        "cooking_time": 40,
        "image": "falafel.jpg",
        "ingredients": ["Нут - 300 г", "Лук - 1 шт", "Чеснок - 3 зубчика", "Кинза", "Петрушка", "Кумин", "Соль, перец", "Масло для жарки"],
        "instructions": ["Замочить нут на ночь", "Измельчить в мясорубке", "Добавить специи и зелень", "Сформировать шарики", "Жарить во фритюре", "До золотистого цвета", "Подавать с соусом тахини", "В пите"]
    },
    32: {
        "name": "Хумус",
        "cooking_time": 10,
        "image": "hummus.jpg",
        "ingredients": ["Нут вареный - 400 г", "Тахини - 100 г", "Лимонный сок - 50 мл", "Чеснок - 2 зубчика", "Оливковое масло", "Паприка", "Соль"],
        "instructions": ["Смешать нут с тахини", "Добавить лимонный сок", "Добавить чеснок и соль", "Измельчить блендером", "Добавить воды до консистенции", "Выложить в тарелку", "Полить маслом", "Посыпать паприкой"]
    },
    33: {
        "name": "Пахлава",
        "cooking_time": 90,
        "image": "baklava.jpg",
        "ingredients": ["Тесто фило - 500 г", "Грецкие орехи - 300 г", "Сахар - 200 г", "Корица", "Мед - 200 г", "Масло сливочное"],
        "instructions": ["Измельчить орехи с сахаром и корицей", "Выкладывать слои теста", "Каждый слой смазывать маслом", "Каждые 2 слоя посыпать орехами", "Верхний слой тоже", "Нарезать ромбиками", "Выпекать 30 минут при 180°C", "Залить медом после выпекания"]
    },
    34: {
        "name": "Эклеры",
        "cooking_time": 60,
        "image": "eclairs.jpg",
        "ingredients": ["Мука - 150 г", "Вода - 200 мл", "Масло - 100 г", "Яйца - 4 шт", "Молоко - 500 мл", "Сахар - 150 г", "Шоколад"],
        "instructions": ["Сварить заварное тесто", "Отсадить эклеры на противень", "Выпекать 25 минут", "Сварить заварной крем", "Начинить эклеры", "Растопить шоколад", "Покрыть эклеры глазурью", "Поставить в холодильник"]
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
    search_query = request.args.get('search', '').strip().lower()
    cart_count = sum(session.get('cart', {}).values())

    recipes = RECIPES.copy()

    if search_query:
        filtered_recipes = {}
        for recipe_id, recipe in recipes.items():
            if search_query in recipe['name'].lower():
                filtered_recipes[recipe_id] = recipe
        recipes = filtered_recipes

    return render_template('culinary.html',
                           username=current_user.name,
                           recipes=recipes,
                           cart_count=cart_count,
                           search_query=search_query)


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
    search_query = request.args.get('search', '').strip().lower()
    cart_count = sum(session.get('cart', {}).values())

    products = PRODUCTS.copy()

    if search_query:
        filtered_products = {}
        for product_id, product in products.items():
            if search_query in product['name'].lower():
                filtered_products[product_id] = product
        products = filtered_products

    return render_template('gardening.html',
                           username=current_user.name,
                           products=products,
                           cart_count=cart_count,
                           search_query=search_query)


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


def find_nearby_places(lon, lat, search_text):
    """Поиск мест рядом с координатами через API организаций"""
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
    db_session.global_init("db/project.db")
    app.run(port=5000, host='127.0.0.1', debug=True)


if __name__ == '__main__':
    main()
