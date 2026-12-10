"""Interface translations: Uzbek (default), Russian, English."""

LANGUAGES = {"uz": "O'zbekcha", "ru": "Русский", "en": "English"}
DEFAULT_LANG = "uz"

_T: dict[str, dict[str, str]] = {
    "nav_leaderboard": {"uz": "Reyting", "ru": "Рейтинг", "en": "Leaderboard"},
    "nav_competitions": {"uz": "Musobaqalar", "ru": "Соревнования", "en": "Competitions"},
    "nav_history": {"uz": "Rank tarixi", "ru": "История ранга", "en": "Rank log"},
    "login": {"uz": "Kirish", "ru": "Войти", "en": "Log in"},
    "logout": {"uz": "Chiqish", "ru": "Выйти", "en": "Log out"},
    "admin": {"uz": "Admin", "ru": "Админ", "en": "Admin"},
    "theme": {"uz": "Mavzu", "ru": "Тема", "en": "Theme"},
    "dark": {"uz": "Tungi", "ru": "Тёмная", "en": "Dark"},
    "light": {"uz": "Kunduzgi", "ru": "Светлая", "en": "Light"},
    "language": {"uz": "Til", "ru": "Язык", "en": "Language"},

    "lb_title": {"uz": "Reyting jadvali", "ru": "Таблица рейтинга", "en": "Leaderboard"},
    "lb_sub": {
        "uz": "Barcha musobaqalar bo'yicha umumiy rank. Jarimalar ayirib hisoblangan.",
        "ru": "Общий ранг по всем соревнованиям. Штрафы уже вычтены.",
        "en": "Overall rank across all competitions. Penalties are already subtracted.",
    },
    "lb_sub_month": {
        "uz": "Oxirgi 30 kunda yig'ilgan rank.",
        "ru": "Ранг, набранный за последние 30 дней.",
        "en": "Rank gained in the last 30 days.",
    },
    "lb_sub_comp": {
        "uz": "Shu musobaqada olingan ballar.",
        "ru": "Очки, полученные в этом соревновании.",
        "en": "Points earned in this competition.",
    },
    "all_time": {"uz": "Umumiy", "ru": "За всё время", "en": "All time"},
    "this_month": {"uz": "Shu oy", "ru": "За месяц", "en": "This month"},
    "col_participant": {"uz": "Ishtirokchi", "ru": "Участник", "en": "Participant"},
    "col_rank": {"uz": "Rank", "ru": "Ранг", "en": "Rank"},
    "col_points": {"uz": "Ball", "ru": "Очки", "en": "Points"},
    "col_contests": {"uz": "Musobaqalar", "ru": "Соревнования", "en": "Contests"},
    "col_penalties": {"uz": "Jarimalar", "ru": "Штрафы", "en": "Penalties"},
    "col_change": {"uz": "30 kun", "ru": "30 дней", "en": "30 days"},
    "no_participants": {
        "uz": "Hozircha ishtirokchilar yo'q.",
        "ru": "Пока нет участников.",
        "en": "No participants yet.",
    },

    "adjust_rank": {"uz": "Rankni o'zgartirish", "ru": "Изменить ранг", "en": "Adjust rank"},
    "participant": {"uz": "Ishtirokchi", "ru": "Участник", "en": "Participant"},
    "points": {"uz": "Ball", "ru": "Очки", "en": "Points"},
    "reason": {"uz": "Sabab (tarixda ko'rinadi)", "ru": "Причина (видна в истории)", "en": "Reason (shown in the log)"},
    "reason_ph": {"uz": "masalan: Haftalik musobaqa #12 g'olibi", "ru": "напр.: Победа в еженедельном #12", "en": "e.g. Won Weekly Contest #12"},
    "competition_opt": {"uz": "Musobaqa (ixtiyoriy)", "ru": "Соревнование (необязательно)", "en": "Competition (optional)"},
    "none": {"uz": "— yo'q —", "ru": "— нет —", "en": "— none —"},
    "add_rank": {"uz": "+ Rank qo'shish", "ru": "+ Добавить ранг", "en": "+ Add rank"},
    "penalty": {"uz": "− Jarima", "ru": "− Штраф", "en": "− Penalty"},
    "add_participant": {"uz": "Ishtirokchi qo'shish", "ru": "Добавить участника", "en": "Add participant"},
    "name": {"uz": "Ism", "ru": "Имя", "en": "Name"},
    "start_rank": {"uz": "Boshlang'ich rank", "ru": "Начальный ранг", "en": "Starting rank"},
    "add": {"uz": "Qo'shish", "ru": "Добавить", "en": "Add"},
    "admin_hint": {
        "uz": "Rank qo'shish va jarima berish uchun admin sifatida kiring.",
        "ru": "Войдите как админ, чтобы добавлять ранг и выдавать штрафы.",
        "en": "Log in as admin to add rank and give penalties.",
    },

    "competitions": {"uz": "Musobaqalar", "ru": "Соревнования", "en": "Competitions"},
    "all_competitions": {"uz": "Barcha musobaqalar", "ru": "Все соревнования", "en": "All competitions"},
    "new_competition": {"uz": "+ Yangi musobaqa", "ru": "+ Новое соревнование", "en": "+ New competition"},
    "no_competitions": {"uz": "Hozircha musobaqalar yo'q.", "ru": "Пока нет соревнований.", "en": "No competitions yet."},
    "status_upcoming": {"uz": "Kutilmoqda", "ru": "Скоро", "en": "Upcoming"},
    "status_live": {"uz": "Jonli", "ru": "Идёт", "en": "Live"},
    "status_ended": {"uz": "Tugagan", "ru": "Завершено", "en": "Ended"},
    "status": {"uz": "Holat", "ru": "Статус", "en": "Status"},
    "description": {"uz": "Tavsif", "ru": "Описание", "en": "Description"},
    "starts_at": {"uz": "Boshlanish vaqti", "ru": "Начало", "en": "Starts at"},
    "min_rank": {"uz": "Minimal rank", "ru": "Мин. ранг", "en": "Min rank"},
    "max_rank": {"uz": "Maksimal rank (0 = cheksiz)", "ru": "Макс. ранг (0 = без лимита)", "en": "Max rank (0 = no limit)"},
    "rank_range": {"uz": "Rank oralig'i", "ru": "Диапазон ранга", "en": "Rank range"},
    "any_rank": {"uz": "har qanday rank", "ru": "любой ранг", "en": "any rank"},
    "prizes": {"uz": "Sovrinlar (1 / 2 / 3-o'rin)", "ru": "Призы (1 / 2 / 3 место)", "en": "Prizes (1st / 2nd / 3rd)"},
    "joined": {"uz": "qatnashchi", "ru": "участн.", "en": "joined"},
    "create": {"uz": "Yaratish", "ru": "Создать", "en": "Create"},
    "save": {"uz": "Saqlash", "ru": "Сохранить", "en": "Save"},
    "entries": {"uz": "Qatnashchilar", "ru": "Участники", "en": "Entries"},
    "no_entries": {"uz": "Hali hech kim qo'shilmagan.", "ru": "Пока никто не записан.", "en": "Nobody has joined yet."},
    "add_to_comp": {"uz": "Musobaqaga qo'shish", "ru": "Записать в соревнование", "en": "Add to competition"},
    "eligible_only": {
        "uz": "Faqat rank oralig'iga mos ishtirokchilar ko'rsatilgan.",
        "ru": "Показаны только участники с подходящим рангом.",
        "en": "Only participants whose rank fits the range are listed.",
    },
    "place": {"uz": "O'rin", "ru": "Место", "en": "Place"},
    "award_place": {"uz": "O'rin berish", "ru": "Присвоить место", "en": "Award place"},
    "award_hint": {
        "uz": "1–3-o'rinlarga sovrin ballari avtomatik qo'shiladi.",
        "ru": "За 1–3 места призовые очки начисляются автоматически.",
        "en": "Prize points for places 1–3 are added automatically.",
    },
    "back": {"uz": "← Orqaga", "ru": "← Назад", "en": "← Back"},

    "history_title": {"uz": "Rank tarixi", "ru": "История ранга", "en": "Rank log"},
    "history_sub": {
        "uz": "Rankning har bir o'zgarishi: qo'shilgan ballar va jarimalar.",
        "ru": "Каждое изменение ранга: начисления и штрафы.",
        "en": "Every rank change: awards and penalties.",
    },
    "recent_changes": {"uz": "So'nggi o'zgarishlar", "ru": "Последние изменения", "en": "Recent changes"},
    "see_all": {"uz": "Hammasi →", "ru": "Все →", "en": "See all →"},
    "no_events": {"uz": "Hali o'zgarishlar yo'q.", "ru": "Пока нет изменений.", "en": "No changes yet."},
    "kind_start": {"uz": "Boshlang'ich rank", "ru": "Начальный ранг", "en": "Starting rank"},
    "kind_award": {"uz": "Rank qo'shildi", "ru": "Начислен ранг", "en": "Rank added"},
    "kind_prize": {"uz": "Musobaqa sovrini", "ru": "Приз соревнования", "en": "Competition prize"},
    "kind_penalty": {"uz": "Jarima", "ru": "Штраф", "en": "Penalty"},
    "all_participants": {"uz": "Barcha ishtirokchilar", "ru": "Все участники", "en": "All participants"},
    "filter": {"uz": "Saralash", "ru": "Фильтр", "en": "Filter"},

    "login_title": {"uz": "Admin kirishi", "ru": "Вход для админа", "en": "Admin login"},
    "password": {"uz": "Parol", "ru": "Пароль", "en": "Password"},
    "wrong_password": {"uz": "Parol noto'g'ri.", "ru": "Неверный пароль.", "en": "Wrong password."},
    "not_configured": {
        "uz": "Admin paroli sozlanmagan (ADMIN_PASSWORD).",
        "ru": "Пароль админа не настроен (ADMIN_PASSWORD).",
        "en": "Admin password is not configured (ADMIN_PASSWORD).",
    },

    "change_password": {"uz": "Parolni o'zgartirish", "ru": "Сменить пароль", "en": "Change password"},
    "set_password": {"uz": "Yangi parol o'rnatish", "ru": "Установить новый пароль", "en": "Set a new password"},
    "first_login_hint": {
        "uz": "Bir martalik parol ishlatildi va endi ishlamaydi. O'zingizning admin parolingizni o'rnating.",
        "ru": "Одноразовый пароль использован и больше не работает. Установите свой пароль администратора.",
        "en": "The one-time password has been used and no longer works. Set your own admin password.",
    },
    "new_password": {"uz": "Yangi parol (kamida 8 belgi)", "ru": "Новый пароль (мин. 8 символов)", "en": "New password (at least 8 characters)"},
    "confirm_password": {"uz": "Parolni takrorlang", "ru": "Повторите пароль", "en": "Repeat password"},
    "err_pw_short": {"uz": "Parol kamida 8 belgidan iborat bo'lishi kerak.", "ru": "Пароль должен быть не короче 8 символов.", "en": "Password must be at least 8 characters."},
    "err_pw_match": {"uz": "Parollar mos kelmadi.", "ru": "Пароли не совпадают.", "en": "Passwords do not match."},
    "pw_changed": {"uz": "Parol saqlandi.", "ru": "Пароль сохранён.", "en": "Password saved."},
    "msg_saved": {"uz": "Saqlandi.", "ru": "Сохранено.", "en": "Saved."},
    "err_name": {"uz": "Ism kiritilmagan.", "ru": "Не указано имя.", "en": "Name is required."},
    "err_points": {"uz": "Ball musbat son bo'lishi kerak.", "ru": "Очки должны быть положительным числом.", "en": "Points must be a positive number."},
    "err_participant": {"uz": "Ishtirokchi topilmadi.", "ru": "Участник не найден.", "en": "Participant not found."},
    "err_rank_range": {
        "uz": "Bu ishtirokchining ranki musobaqa oralig'iga mos emas.",
        "ru": "Ранг участника не подходит для этого соревнования.",
        "en": "This participant's rank is outside the competition's range.",
    },
    "not_found": {"uz": "Sahifa topilmadi.", "ru": "Страница не найдена.", "en": "Page not found."},
}


def translator(lang: str):
    lang = lang if lang in LANGUAGES else DEFAULT_LANG

    def t(key: str) -> str:
        entry = _T.get(key)
        if entry is None:
            return key
        return entry.get(lang) or entry["en"]

    return t


def all_keys() -> dict[str, dict[str, str]]:
    return _T
