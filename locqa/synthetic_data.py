"""
Generates realistic Grand Mobile localization datasets (RU, KK, UZ, EN)
with exactly 100 seeded errors across all 11 categories for benchmarking and development.
"""

import json
import os
from typing import Dict, Any, Tuple


def generate_grand_mobile_datasets() -> Tuple[Dict[str, str], Dict[str, str], Dict[str, str], Dict[str, str], Dict[str, Any]]:
    """
    Returns:
        ru_strings: Dict[str, str]
        kk_strings: Dict[str, str] (with 100 seeded errors)
        uz_strings: Dict[str, str]
        en_strings: Dict[str, str]
        metadata: Dict[str, Dict[str, Any]] (containing @key descriptions)
    """
    ru: Dict[str, str] = {}
    kk: Dict[str, str] = {}
    uz: Dict[str, str] = {}
    en: Dict[str, str] = {}
    meta: Dict[str, Dict[str, Any]] = {}

    # Helper to add valid baseline entries
    def add(k: str, r: str, k_valid: str, u: str, e: str, desc: str = ""):
        ru[k] = r
        kk[k] = k_valid
        uz[k] = u
        en[k] = e
        if desc:
            meta[k] = {"description": desc}

    # 1. Clean Baseline Grand Mobile Game Strings (Garage, Taxi, Inventory, UI, Chat, Factions)
    add("app_name", "Grand Mobile", "Grand Mobile", "Grand Mobile", "Grand Mobile", "Название игры (бренд)")
    add("common_ok", "ОК", "ОК", "OK", "OK", "Кнопка подтверждения")
    add("common_yes", "Да", "Иә", "Ha", "Yes", "Кнопка Да")
    add("common_no", "Нет", "Жоқ", "Yo'q", "No", "Кнопка Нет")
    add("common_cancel_btn", "Отмена", "Бас тарту", "Bekor qilish", "Cancel", "Кнопка отмены")
    add("common_back_btn", "Назад", "Артқа", "Orqaga", "Back", "Кнопка назад")
    add("common_save_btn", "Сохранить", "Сақтау", "Saqlash", "Save", "Кнопка сохранить")
    add("common_close_btn", "Закрыть", "Жабу", "Yopish", "Close", "Кнопка закрыть")
    add("common_confirm_btn", "Подтвердить", "Растау", "Tasdiqlash", "Confirm", "Кнопка подтверждения")
    add("common_level_badge", "LVL {lvl}", "LVL {lvl}", "LVL {lvl}", "LVL {lvl}", "Бейдж уровня игрока")
    add("common_fps_counter", "{count} FPS", "{count} FPS", "{count} FPS", "{count} FPS", "Счетчик кадров")
    add("common_online_status", "Онлайн: {count}/1000", "Онлайн: {count}/1000", "Onlayn: {count}/1000", "Online: {count}/1000", "Статус онлайна на сервере")
    add("common_money_format", "${amount}", "${amount}", "${amount}", "${amount}", "Формат денег")

    # Main HUD & Navigation
    add("hud_map_btn", "Карта", "Карта", "Xarita", "Map", "Кнопка открытия карты GPS")
    add("hud_inventory_btn", "Инвентарь", "Мүкәммал", "Inventar", "Inventory", "Кнопка открытия рюкзака")
    add("hud_radio_btn", "Рация", "Рация", "Ratsiya", "Walkie-talkie", "Кнопка рации")
    add("hud_report_btn", "Репорт", "Репорт", "Hisobot", "Report", "Кнопка обращения к администрации")
    add("hud_speedometer_unit", "{speed} км/ч", "{speed} км/сағ", "{speed} km/soat", "{speed} km/h", "Спидометр авто")
    add("hud_fuel_level", "Топливо: {fuel} л", "Жанармай: {fuel} л", "Yoqilg'i: {fuel} l", "Fuel: {fuel} l", "Остаток бензина в баке")

    # Roleplay & Jobs: Taxi Driver
    add("job_taxi_title", "Таксопарк", "Таксопарк", "Taksopark", "Taxi Depot", "Экран работы таксиста")
    add("job_taxi_accept_btn", "Принять заказ", "Тапсырысты қабылдау", "Buyurtmani qabul qilish", "Accept order", "Кнопка принятия заказа такси")
    add("job_taxi_complete_btn", "Завершить заказ", "Тапсырысты аяқтау", "Buyurtmani yakunlash", "Finish order", "Кнопка завершения поездки")
    add("job_taxi_fare", "Стоимость поездки: ${cost}", "Жол жүру құны: ${cost}", "Yo'l haqi: ${cost}", "Trip cost: ${cost}", "Стоимость заказа такси")

    # Factions & Police
    add("faction_police_badge", "Полиция Департаменты", "Полиция департаменті", "Politsiya departamenti", "Police Department", "Название фракции полиции")
    add("faction_arrest_btn", "Арестовать", "Тұтқындау", "Hibsga olish", "Arrest", "Действие наручники и арест")
    add("faction_fine_btn", "Выписать штраф", "Айыппұл салу", "Jarima yozish", "Issue fine", "Кнопка оформления штрафа ПДД")
    add("faction_storage_btn", "Склад фракции", "Фракция қоймасы", "Fraksiya ombori", "Faction storage", "Кнопка склада оружия")

    # Settings & Sound
    add("settings_title", "Настройки", "Баптаулар", "Sozlamalar", "Settings", "Заголовок меню настроек")
    add("settings_graphics_tab", "Графика", "Графика", "Grafika", "Graphics", "Вкладка графики")
    add("settings_sound_tab", "Звук", "Дыбыс", "Ovoz", "Sound", "Вкладка звука")
    add("settings_controls_tab", "Управление", "Басқару", "Boshqaruv", "Controls", "Вкладка управления")
    add("settings_music_vol", "Громкость музыки", "Музыка дыбысы", "Musiqa ovozi", "Music volume", "Ползунок громкости музыки")
    add("settings_sfx_vol", "Звуковые эффекты", "Дыбыстық әсерлер", "Ovoz effektlari", "Sound effects", "Ползунок эффектов")

    # Bank & ATM
    add("bank_atm_title", "Банкомат", "Банкомат", "Bankomat", "ATM", "Экран банкомата")
    add("bank_deposit_btn", "Внести деньги", "Ақша салу", "Pul kiritish", "Deposit money", "Кнопка пополнения")
    add("bank_withdraw_btn", "Снять деньги", "Ақша шешу", "Pul yechish", "Withdraw money", "Кнопка снятия наличных")
    add("bank_transfer_btn", "Перевести", "Аудару", "O'tkazish", "Transfer", "Кнопка перевода игроку")
    add("bank_balance_lbl", "Баланс карты: ${amount}", "Карта теңгерімі: ${amount}", "Karta balansi: ${amount}", "Card balance: ${amount}", "Остаток на счете")

    # -------------------------------------------------------------
    # NOW: 100 Seeded Errors across all 11 Categories in kk!
    # -------------------------------------------------------------

    # Category 1: untranslated (9 errors)
    err_untranslated = [
        ("err_untrans_01_btn", "Активировать промокод", "Promokodni faollashtirish", "Activate promo code", "Кнопка промокода"),
        ("err_untrans_02_desc", "Пополните счет на 500 Grand Coins и получите бонусный кейс.", "500 Grand Coins hisobingizni to'ldiring va bonus oling.", "Top up 500 Grand Coins and get a bonus case.", "Описание акции"),
        ("err_untrans_03_title", "Ежедневные награды", "Kunlik mukofotlar", "Daily rewards", "Заголовок наград"),
        ("err_untrans_04_tip", "Не передавайте пароль от своего аккаунта третьим лицам.", "Akkaunt parolingizni hech kimga bermang.", "Do not share your password with anyone.", "Совет безопасности"),
        ("err_untrans_05_btn", "Покинуть семью", "Oilani tark etish", "Leave family", "Кнопка выхода из семьи"),
        ("err_untrans_06_msg", "Вы успешно приобрели автомобиль {car}!", "{car} avtomobilini muvaffaqiyatli sotib oldingiz!", "You have successfully bought {car}!", "Уведомление о покупке авто"),
        ("err_untrans_07_lbl", "Номер лицензии на оружие", "Qurol litsenziyasi raqami", "Gun license number", "Поле лицензии"),
        ("err_untrans_08_alert", "Внимание: низкий заряд аккумулятора автомобиля!", "Diqqat: avtomobil akkumulyatori quvvati past!", "Warning: low car battery!", "Предупреждение о поломке"),
        ("err_untrans_09_tab", "Черный рынок", "Qora bozor", "Black market", "Вкладка рынка"),
    ]
    for k, r, u, e, desc in err_untranslated:
        ru[k] = r
        # untranslated: key missing in kk or empty
        if "05" in k:
            kk[k] = ""  # empty string
        # others simply omitted from kk dictionary
        uz[k] = u
        en[k] = e
        meta[k] = {"description": desc}

    # Category 2: same_as_source (10 errors - literal Russian copy-paste without exemption)
    err_same_as_source = [
        ("err_same_01_btn", "Настройки графики", "Настройки графики", "Grafika sozlamalari", "Graphics settings", "Кнопка настроек"),
        ("err_same_02_title", "Гараж игрока", "Гараж игрока", "O'yinchi garaji", "Player garage", "Заголовок гаража"),
        ("err_same_03_action", "Купить бизнес", "Купить бизнес", "Biznes sotib olish", "Buy business", "Кнопка покупки бизнеса"),
        ("err_same_04_btn", "Выйти из игры", "Выйти из игры", "O'yindan chiqish", "Exit game", "Кнопка выхода"),
        ("err_same_05_lbl", "Личный транспорт", "Личный транспорт", "Shaxsiy transport", "Personal vehicle", "Надпись меню"),
        ("err_same_06_msg", "Добро пожаловать на сервер Grand Mobile!", "Добро пожаловать на сервер Grand Mobile!", "Grand Mobile serveriga xush kelibsiz!", "Welcome to Grand Mobile server!", "Приветствие"),
        ("err_same_07_btn", "Сменить скин", "Сменить скин", "Skinni o'zgartirish", "Change skin", "Кнопка гардероба"),
        ("err_same_08_lbl", "Список нарушителей", "Список нарушителей", "Qoidabuzarlar ro'yxati", "Rule breakers list", "Админ панель"),
        ("err_same_09_tab", "История штрафов", "История штрафов", "Jarimalar tarixi", "Fines history", "Вкладка ГИБДД"),
        ("err_same_10_btn", "Оплатить налоги", "Оплатить налоги", "Soliqlarni to'lash", "Pay taxes", "Кнопка налоговой"),
    ]
    for k, r, k_val, u, e, desc in err_same_as_source:
        ru[k] = r
        kk[k] = k_val  # Exact Russian string in Kazakh file!
        uz[k] = u
        en[k] = e
        meta[k] = {"description": desc}

    # Category 3: placeholder_mismatch (9 errors)
    err_placeholder = [
        ("err_ph_01_msg", "У игрока {name} осталось {count} аптечек", "Ойыншыда {name} бар болғаны {cnt} алғашқы көмек қобдишасы қалды", "O'yinchida {name} {count} ta dori qoldi", "Player {name} has {count} first aid kits left", "Уведомление об инвентаре"),
        ("err_ph_02_msg", "Сервер будет перезагружен через {minutes} минут", "Сервер {min} минуттан кейін қайта жүктеледі", "Server {minutes} daqiqadan so'ng qayta yuklanadi", "Server will restart in {minutes} minutes", "Оповещение рестарта"),
        ("err_ph_03_msg", "Вы перевели ${amount} игроку {player}", "Сіз ${amount} ақша аудардыңыз", "Siz ${amount} pulni {player} o'yinchisiga o'tkazdingiz", "You transferred ${amount} to player {player}", "Перевод денег (пропущен {player})"),
        ("err_ph_04_msg", "Штраф в размере ${cost} оплачен", "Айыппұл төленді: ${price}", "Jarima to'landi: ${cost}", "Fine in amount of ${cost} paid", "Оплата штрафа"),
        ("err_ph_05_msg", "Уровень персонажа повышен до {lvl}!", "Кейіпкер деңгейі {Level} деңгейіне көтерілді!", "Qahramon darajasi {lvl} ga oshdi!", "Character level increased to {lvl}!", "Повышение уровня (регистр {Level})"),
        ("err_ph_06_msg", "Администратор {admin} выдал вам мут на {time} минут", "Әкімші {admin} сізге мут берді", "Administrator {admin} sizga {time} daqiqaga mut berdi", "Admin {admin} muted you for {time} minutes", "Мут (пропущен {time})"),
        ("err_ph_07_msg", "Вы успешно продали бизнес за ${price}", "Сіз бизнесті ${price} бағасына саттыңыз ({extra_id})", "Siz biznesni ${price} ga sotdingiz", "You successfully sold the business for ${price}", "Лишний плейсхолдер {extra_id}"),
        ("err_ph_08_msg", "Игрок {nick} приглашает вас в семью {family}", "Ойыншы {nick} сізді отбасына шақырады {family", "O'yinchi {nick} sizni {family} oilasiga taklif qilmoqda", "Player {nick} invites you to family {family}", "Несбалансированная скобка"),
        ("err_ph_09_msg", "До завершения рейса осталось {distance} метров", "Рейстің аяқталуына қалды", "Masofa tugashiga {distance} metr qoldi", "{distance} meters left to finish trip", "Полностью потерян плейсхолдер"),
    ]
    for k, r, k_val, u, e, desc in err_placeholder:
        ru[k] = r
        kk[k] = k_val
        uz[k] = u
        en[k] = e
        meta[k] = {"description": desc}

    # Category 4: plural_mismatch (9 errors)
    err_plural = [
        ("err_plur_01_cars", "{count, plural, =0{Нет автомобилей} one{{count} автомобиль} few{{count} автомобиля} other{{count} автомобилей}}", "{count} автокөлік бар", "{count, plural, one{{count} mashina} other{{count} mashina}}", "{count, plural, one{{count} car} other{{count} cars}}", "Гараж авто (ICU потерян)"),
        ("err_plur_02_days", "{count, plural, one{Остался {count} день} other{Осталось {count} дней}}", "{count, plural, one{Қалды {count} күн}}", "{count, plural, one{{count} kun qoldi} other{{count} kun qoldi}}", "{count, plural, one{{count} day left} other{{count} days left}}", "Срок аренды (нет формы other)"),
        ("err_plur_03_items", "{count, plural, =0{Пусто} one{{count} предмет} other{{count} предметов}}", "мүкәммалда заттар жоқ", "{count, plural, one{{count} narsa} other{{count} narsa}}", "{count, plural, =0{Empty} one{{count} item} other{{count} items}}", "Инвентарь предметов"),
        ("err_plur_04_players", "{count, plural, one{{count} игрок рядом} other{{count} игроков рядом}}", "{cnt, plural, one{{cnt} ойыншы жақын} other{{cnt} ойыншы жақын}}", "{count, plural, other{{count} o'yinchi}}", "{count, plural, other{{count} players}}", "Переменная {cnt} вместо {count}"),
        ("err_plur_05_warns", "{count, plural, one{{count} предупреждение} other{{count} предупреждений}}", "{count, plural, one{{count} варн}", "{count, plural, other{{count} ta ogohlantirish}}", "{count, plural, other{{count} warns}}", "Сломанная скобка в ICU"),
        ("err_plur_06_coins", "{count, plural, one{{count} Grand Coin} other{{count} Grand Coins}}", "{count} Grand Coins монеталары", "{count, plural, other{{count} Grand Coins}}", "{count, plural, other{{count} Grand Coins}}", "Пропуск ICU синтаксиса"),
        ("err_plur_07_hours", "{hours, plural, one{{hours} час} few{{hours} часа} other{{hours} часов}}", "{hours, plural, one{{hours} сағат}}", "{hours, plural, other{{hours} soat}}", "{hours, plural, other{{hours} hours}}", "Нет формы other"),
        ("err_plur_08_tickets", "{count, plural, one{{count} билет} other{{count} билетов}}", "{count, plural, =1{{count} билет}}", "{count, plural, other{{count} ta bilet}}", "{count, plural, other{{count} tickets}}", "Отсутствует other"),
        ("err_plur_09_tasks", "{count, plural, one{{count} квест} other{{count} квестов}}", "{tasks, plural, one{{tasks} тапсырма} other{{tasks} тапсырма}}", "{count, plural, other{{count} vazifa}}", "{count, plural, other{{count} quests}}", "Неверное имя переменной tasks"),
    ]
    for k, r, k_val, u, e, desc in err_plural:
        ru[k] = r
        kk[k] = k_val
        uz[k] = u
        en[k] = e
        meta[k] = {"description": desc}

    # Category 5: glossary_violation (10 errors - prohibited translations of gaming terms)
    err_glossary = [
        ("err_gloss_01_menu", "Вступить во фракцию", "Бөлімге кіру", "Fraksiyaga qo'shilish", "Join faction", "Меню фракций (бөлім вместо фракция)"),
        ("err_gloss_02_msg", "Создать свою семью", "Өз кланыңызды құру", "O'z oilangizni yaratish", "Create family", "Клан вместо отбасы"),
        ("err_gloss_03_shop", "Купить 1000 Grand Coins", "1000 Үлкен монеталар сатып алу", "1000 Grand Coins sotib olish", "Buy 1000 Grand Coins", "Үлкен монеталар вместо Grand Coins"),
        ("err_gloss_04_biz", "Купить прибыльный бизнес", "Табысты кәсіп сатып алу", "Foydali biznes sotib olish", "Buy profitable business", "кәсіп вместо бизнес"),
        ("err_gloss_05_warn", "Вам выдан варн от администрации", "Әкімшіліктен ескерту алдыңыз", "Sizga ma'muriyatdan warn berildi", "You received a warn from administration", "ескерту вместо варн"),
        ("err_gloss_06_truck", "Арендовать фуру дальнобойщика", "Жүк көлігін жалға алу", "Furani ijaraga olish", "Rent trucker's truck", "жүк көлігі вместо фура"),
        ("err_gloss_07_donate", "Открыть магазин доната", "Қайырымдылық дүкенін ашу", "Donat do'konini ochish", "Open donate shop", "қайырымдылық вместо донат"),
        ("err_gloss_08_pass", "Купить премиум баттлпас", "Премиум шайқас рұқсатнамасын алу", "Premium battlepass sotib olish", "Buy premium battlepass", "шайқас рұқсатнамасы"),
        ("err_gloss_09_mute", "Вы получили мут чата на 30 минут", "Сіз 30 минутқа чат тыйымын алдыңыз", "Siz 30 daqiqalik chat mutini oldingiz", "You received a chat mute for 30 minutes", "чат тыйымы вместо мут"),
        ("err_gloss_10_gc", "Баланс ГК на счету", "Есепшоттағы алтын теңгелер", "Hisobdagi GC balansi", "GC balance on account", "алтын теңгелер вместо ГК"),
    ]
    for k, r, k_val, u, e, desc in err_glossary:
        ru[k] = r
        kk[k] = k_val
        uz[k] = u
        en[k] = e
        meta[k] = {"description": desc}

    # Category 6: length_overflow (9 errors - UI buttons overflowing)
    err_overflow = [
        ("garage_rent_button", "Арендовать", "Жалға алу үшін басыңыз", "Ijaraga olish", "Rent", "Кнопка аренды гаража"),
        ("btn_buy_car", "Купить", "Сатып алу батырмасын басыңыз", "Sotib olish", "Buy", "Кнопка покупки авто"),
        ("btn_spawn_enter", "Вход", "Сервер әлеміне кіру үшін осында басыңыз", "Kirish", "Enter", "Кнопка входа"),
        ("tab_faq_help", "Помощь", "Ойыншыларға көмек көрсету бөлімі", "Yordam", "Help", "Вкладка помощи"),
        ("btn_exit_vehicle", "Выйти", "Көліктен дереу шығу үшін басыңыз", "Chiqish", "Exit", "Кнопка выхода из авто"),
        ("btn_equip_weapon", "Надеть", "Қаруды қолыңызға тағып алыңыз", "Taqish", "Equip", "Кнопка экипировки"),
        ("btn_repair_car", "Починить", "Көлікті шеберханада толық жөндеу", "Tuzatish", "Repair", "Кнопка ремонта"),
        ("btn_refuel_car", "Заправить", "Жанармай құю станциясында толтыру", "Yoqilg'i quyish", "Refuel", "Кнопка заправки"),
        ("tab_tuning_menu", "Тюнинг", "Автокөлікті тюнингтеу және жақсарту", "Tuning", "Tuning", "Вкладка тюнинга"),
    ]
    for k, r, k_val, u, e, desc in err_overflow:
        ru[k] = r
        kk[k] = k_val
        uz[k] = u
        en[k] = e
        meta[k] = {"description": desc}

    # Category 7: machine_translation_suspect (9 errors - Russian syntax calques)
    err_mt = [
        ("err_mt_01_click", "Покупка в один клик", "Бір кликте сатып алу", "Bir bosishda xarid", "One-click purchase", "Калька 'в один клик'"),
        ("err_mt_02_click", "Оформить заказ в 1 клик", "1 кликте тапсырыс беру", "1 bosishda buyurtma", "1-click order", "Калька 'в 1 клик'"),
        ("err_mt_03_press", "Нажмите на экран для продолжения", "Үстіне басыңыз экранның жалғастыру үшін", "Davom etish uchun ekranni bosing", "Tap screen to continue", "Калька 'нажмите на' + SVO"),
        ("err_mt_04_during", "В течение часа действует скидка", "Сағат ағымында жеңілдік жүреді", "Bir soat ichida chegirma amal qiladi", "Discount active for an hour", "Калька 'в течение' -> ағымында"),
        ("err_mt_05_during", "Штраф аннулируется в течение дня", "Күн ағымында айыппұл жойылады", "Kun davomida jarima bekor qilinadi", "Fine voided during the day", "Калька 'в течение дня'"),
        ("err_mt_06_mistake", "Вы были оштрафованы по ошибке", "Сізге қателік бойынша айыппұл салынды", "Sizga xatolik bilan jarima solindi", "You were fined by mistake", "Калька 'по ошибке'"),
        ("err_mt_07_order", "Занимайте очередь по порядку", "Кезек бойынша тұрыңыздар", "Tartib bilan navbatga turing", "Queue in order", "Калька 'по порядку'"),
        ("err_mt_08_svo", "Откройте настройки игры", "Ашыңыз баптауларды ойынның", "O'yin sozlamalarini oching", "Open game settings", "SVO порядок слов"),
        ("err_mt_09_svo", "Выберите ваш сервер", "Таңдаңыз өз серверіңізді", "O'z serveringizni tanlang", "Choose your server", "SVO порядок слов"),
    ]
    for k, r, k_val, u, e, desc in err_mt:
        ru[k] = r
        kk[k] = k_val
        uz[k] = u
        en[k] = e
        meta[k] = {"description": desc}

    # Category 8: inconsistent_term (9 errors - inconsistent translations across keys)
    # Target canonical for "Настройки" is "Баптаулар" (used in settings_title).
    # Outliers: "Параметрлер", "Реттеулер", "Қондырғылар"
    err_inconsistent = [
        ("settings_screen_header", "Настройки", "Параметрлер", "Sozlamalar", "Settings", "Несогласованный перевод термина Настройки"),
        ("chat_settings_btn", "Настройки", "Реттеулер", "Sozlamalar", "Settings", "Несогласованный перевод термина Настройки"),
        ("audio_settings_btn", "Настройки", "Қондырғылар", "Sozlamalar", "Settings", "Несогласованный перевод термина Настройки"),
        # Target canonical for "Арендовать" is "Жалға алу". Outlier: "Арендалау"
        ("bike_rent_action", "Арендовать", "Арендалау", "Ijaraga olish", "Rent", "Несогласованный перевод Арендовать"),
        ("boat_rent_action", "Арендовать", "Прокатқа алу", "Ijaraga olish", "Rent", "Несогласованный перевод Арендовать"),
        # Target canonical for "Отмена" is "Бас тарту". Outlier: "Болдырмау"
        ("dialog_cancel_action", "Отмена", "Болдырмау", "Bekor qilish", "Cancel", "Несогласованный перевод Отмена"),
        ("trade_cancel_action", "Отмена", "Күшін жою", "Bekor qilish", "Cancel", "Несогласованный перевод Отмена"),
        # Target canonical for "Подтвердить" is "Растау". Outlier: "Мақұлдау"
        ("order_confirm_action", "Подтвердить", "Мақұлдау", "Tasdiqlash", "Confirm", "Несогласованный перевод Подтвердить"),
        ("quest_confirm_action", "Подтвердить", "Құптау", "Tasdiqlash", "Confirm", "Несогласованный перевод Подтвердить"),
    ]
    for k, r, k_val, u, e, desc in err_inconsistent:
        ru[k] = r
        kk[k] = k_val
        uz[k] = u
        en[k] = e
        meta[k] = {"description": desc}

    # Category 9: suffix_harmony (10 errors - synharmonic violation after dynamic variable)
    err_suffix = [
        ("err_suff_01_target", "Отправляйтесь к {player} для передачи посылки", "{player}-ға сәлемдемені жеткізу үшін барыңыз", "{player} ga posilkani yetkazish uchun boring", "Go to {player} to deliver package", "Жесткий аффикс {player}-ға"),
        ("err_suff_02_name", "Передать ключи игроку {name}", "Кілттерді {name}-ге беру", "Kalitlarni {name} ga berish", "Hand keys to {name}", "Жесткий аффикс {name}-ге"),
        ("err_suff_03_nick", "Автомобиль игрока {nick}", "{nick}-ның көлігі", "{nick} ning avtomobili", "Player {nick}'s car", "Жесткий аффикс {nick}-ның"),
        ("err_suff_04_target", "Вы получили перевод от {sender}", "Сіз {sender}-дан ақша аударымын алдыңыз", "Siz {sender} dan pul o'tkazmasini oldingiz", "You received transfer from {sender}", "Жесткий аффикс {sender}-дан"),
        ("err_suff_05_player", "Полицейский объявил {player} в розыск", "Полиция {player}-ны іздеуге жариялады", "Politsiya {player} ni qidiruvga berdi", "Police put {player} on wanted list", "Жесткий аффикс {player}-ны"),
        ("err_suff_06_friend", "Познакомьтесь с {friend}", "{friend}-мен танысыңыз", "{friend} bilan tanishing", "Meet {friend}", "Жесткий аффикс {friend}-мен"),
        ("err_suff_07_user", "Позвонить {user}", "{user}-ға қоңырау шалу", "{user} ga qo'ng'iroq qilish", "Call {user}", "Жесткий аффикс {user}-ға"),
        ("err_suff_08_lvl", "Доступно игрокам выше {lvl} уровня", "{lvl}-ден жоғары ойыншыларға қолжетімді", "{lvl} dan yuqori o'yinchilarga ochiq", "Available to players above level {lvl}", "Жесткий аффикс {lvl}-ден"),
        ("err_suff_09_count", "Собрать более {count} ящиков", "{count}-дан астам жәшік жинау", "{count} dan ortiq quti yig'ish", "Collect more than {count} crates", "Жесткий аффикс {count}-дан"),
        ("err_suff_10_target", "Следовать за {target}", "{target}-ді бақылау", "{target} ni kuzatish", "Follow {target}", "Жесткий аффикс {target}-ді"),
    ]
    for k, r, k_val, u, e, desc in err_suffix:
        ru[k] = r
        kk[k] = k_val
        uz[k] = u
        en[k] = e
        meta[k] = {"description": desc}

    # Category 10: orthography (9 errors - Russian homoglyphs in Kazakh specific letters)
    err_ortho = [
        ("err_ortho_01_err", "Произошла ошибка соединения", "Байланыс кате орын алды", "Ulanish xatosi yuz berdi", "Connection error occurred", "кате вместо қате"),
        ("err_ortho_02_and", "Полиция и скорая помощь", "Полиция жане жедел жәрдем", "Politsiya va tez yordam", "Police and ambulance", "жане вместо және"),
        ("err_ortho_03_for", "Предметы для тюнинга", "Тюнинг ушин бөлшектер", "Tuning uchun ehtiyot qismlar", "Parts for tuning", "ушин вместо үшін"),
        ("err_ortho_04_help", "Скорая помощь в пути", "Жедел комек жолда келеді", "Tez yordam yo'lda", "Ambulance on the way", "комек вместо көмек"),
        ("err_ortho_05_room", "Комната отдыха фракции", "Фракцияның демалыс болмесі", "Fraksiya dam olish xonasi", "Faction rest room", "болме вместо бөлме"),
        ("err_ortho_06_fine", "Оплатите неоплаченный штраф", "Төленбеген айыппулды төлеңіз", "To'lanmagan jarimani to'lang", "Pay unpaid fine", "айыппул вместо айыппұл"),
        ("err_ortho_07_money", "У вас недостаточно денег", "Сізде акша жеткіліксіз", "Sizda pul yetarli emas", "You don't have enough money", "акша вместо ақша"),
        ("err_ortho_08_last", "Последнее посещение сервера", "Серверге сонгы кіру уақыты", "Serverga oxirgi kirish", "Last server visit", "сонгы вместо соңғы"),
        ("err_ortho_09_retry", "Попробуйте снова через минуту", "Бір минуттан соң кайтадан көріңіз", "Bir daqiqadan so'ng qayta urinib ko'ring", "Try again in a minute", "кайтадан вместо қайтадан"),
    ]
    for k, r, k_val, u, e, desc in err_ortho:
        ru[k] = r
        kk[k] = k_val
        uz[k] = u
        en[k] = e
        meta[k] = {"description": desc}

    # Category 11: wrong_language (8 errors - Uzbek or English words inside Kazakh ARB)
    err_wrong_lang = [
        ("err_wlang_01_uz", "Нажмите для открытия меню", "Menyuni ochish uchun bosing", "Menyuni ochish uchun bosing", "Tap to open menu", "Узбекский текст 'uchun bosing'"),
        ("err_wlang_02_uz", "Требуется водительское удостоверение", "Haydovchilik guvohnomasi kerak", "Haydovchilik guvohnomasi kerak", "Driver's license required", "Узбекский текст 'kerak'"),
        ("err_wlang_03_uz", "Раздел пуст", "Ushbu bo'lim bo'sh", "Ushbu bo'lim bo'sh", "Section is empty", "Узбекский текст 'bo'lim'"),
        ("err_wlang_04_uz", "Добро пожаловать в игру", "O'yinga xush kelibsiz", "O'yinga xush kelibsiz", "Welcome to the game", "Узбекский текст 'xush kelibsiz'"),
        ("err_wlang_05_uz", "Сохранить изменения", "O'zgarishlarni saqlash", "O'zgarishlarni saqlash", "Save changes", "Узбекский текст 'saqlash'"),
        ("err_wlang_06_en", "Настройки", "Settings", "Sozlamalar", "Settings", "Английский текст в казахском переводе"),
        ("err_wlang_07_en", "Подтвердить", "Confirm", "Tasdiqlash", "Confirm", "Английский текст в казахском переводе"),
        ("err_wlang_08_en", "Отмена", "Cancel", "Bekor qilish", "Cancel", "Английский текст в казахском переводе"),
    ]
    for k, r, k_val, u, e, desc in err_wrong_lang:
        ru[k] = r
        kk[k] = k_val
        uz[k] = u
        en[k] = e
        meta[k] = {"description": desc}

    return ru, kk, uz, en, meta


def save_datasets(target_dir: str = ".") -> None:
    """Saves generated ARB files to target directory."""
    ru, kk, uz, en, meta = generate_grand_mobile_datasets()

    from .parser import ARBParser

    os.makedirs(target_dir, exist_ok=True)

    ARBParser.save(os.path.join(target_dir, "intl_ru.arb"), ru, meta, {"@@locale": "ru"})
    ARBParser.save(os.path.join(target_dir, "intl_kk.arb"), kk, meta, {"@@locale": "kk"})
    ARBParser.save(os.path.join(target_dir, "intl_uz.arb"), uz, meta, {"@@locale": "uz"})
    ARBParser.save(os.path.join(target_dir, "intl_en.arb"), en, meta, {"@@locale": "en"})


if __name__ == "__main__":
    save_datasets(".")
