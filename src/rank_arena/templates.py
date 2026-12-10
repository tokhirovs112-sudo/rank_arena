"""HTML templates (Jinja2), kept in Python so they bundle into the Worker."""

BASE = r"""<!doctype html>
<html lang="{{ lang }}" data-theme="{{ theme }}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{% block title %}{{ t('nav_leaderboard') }}{% endblock %} · RankArena</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
<link rel="stylesheet" href="/static/style.css?v=1">
<script>
  (function () {
    var m = document.cookie.match(/(?:^|; )theme=(dark|light)/);
    var theme = m ? m[1] : (window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    document.documentElement.setAttribute('data-theme', theme);
  })();
</script>
</head>
<body>
<header class="topbar">
  <a class="logo" href="/">Rank<span>Arena</span></a>
  <nav class="mainnav">
    <a href="/" class="{{ 'active' if section == 'leaderboard' }}">{{ t('nav_leaderboard') }}</a>
    <a href="/competitions" class="{{ 'active' if section == 'competitions' }}">{{ t('nav_competitions') }}</a>
    <a href="/history" class="{{ 'active' if section == 'history' }}">{{ t('nav_history') }}</a>
  </nav>
  <div class="tools">
    <form method="get" action="/lang" class="langform">
      <input type="hidden" name="next" value="{{ current_path }}">
      <label class="sr-only" for="lang-select">{{ t('language') }}</label>
      <select id="lang-select" name="code" onchange="this.form.submit()">
        {% for code, label in languages.items() %}
        <option value="{{ code }}" {{ 'selected' if code == lang }}>{{ label }}</option>
        {% endfor %}
      </select>
      <noscript><button type="submit">OK</button></noscript>
    </form>
    <button type="button" class="iconbtn" id="theme-toggle" aria-label="{{ t('theme') }}" title="{{ t('dark') }} / {{ t('light') }}">
      <svg class="icon-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>
      <svg class="icon-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
    </button>
    {% if is_admin %}
      <a class="btn ghost" href="/admin/password">{{ t('change_password') }}</a>
      <form method="post" action="/logout"><button class="btn ghost" type="submit">{{ t('logout') }}</button></form>
    {% else %}
      <a class="btn ghost" href="/login">{{ t('login') }}</a>
    {% endif %}
  </div>
</header>
{% if flash %}<div class="flash {{ flash_kind }}" role="status">{{ flash }}</div>{% endif %}
<div class="page">
{% block content %}{% endblock %}
</div>
<script src="/static/app.js?v=1"></script>
</body>
</html>
"""

STATUS_BADGE = r"""{% macro badge(status) -%}
<span class="badge badge-{{ status }}">{{ t('status_' ~ status) }}</span>
{%- endmacro %}
{% macro delta(value) -%}
<span class="delta {{ 'pos' if value > 0 else ('neg' if value < 0 else '') }}">{{ '+' if value > 0 }}{{ value }}</span>
{%- endmacro %}
{% macro event_row(e) -%}
<li class="event">
  <div>
    <div class="event-who">{{ e.participant_name }}</div>
    <div class="muted small">
      {{ t('kind_' ~ e.kind) }}{% if e.reason %} · {{ e.reason }}{% endif %}{% if e.competition_name %} · {{ e.competition_name }}{% endif %}
    </div>
    <div class="muted tiny">{{ e.created_at }}</div>
  </div>
  {{ delta(e.delta) }}
</li>
{%- endmacro %}
"""

LEADERBOARD = r"""{% extends "base.html" %}
{% from "macros.html" import badge, delta, event_row with context %}
{% block content %}
<div class="layout">
<main class="main">
  <div><h1>{{ t('lb_title') }}</h1>
  <p class="muted lead">{{ subtitle }}</p></div>
  <div class="tabs" role="tablist">
    <a role="tab" class="pill {{ 'active' if view == 'all' }}" href="/?view=all">{{ t('all_time') }}</a>
    <a role="tab" class="pill {{ 'active' if view == 'month' }}" href="/?view=month">{{ t('this_month') }}</a>
    {% if competitions %}
    <form method="get" action="/" class="inline">
      <input type="hidden" name="view" value="comp">
      <label class="sr-only" for="comp-filter">{{ t('competitions') }}</label>
      <select id="comp-filter" name="comp" class="pill-select {{ 'active' if view == 'comp' }}" onchange="this.form.submit()">
        <option value="">{{ t('competitions') }}…</option>
        {% for c in competitions %}<option value="{{ c.id }}" {{ 'selected' if comp_id == c.id }}>{{ c.name }}</option>{% endfor %}
      </select>
      <noscript><button type="submit">OK</button></noscript>
    </form>
    {% endif %}
  </div>

  <div class="card table-wrap">
    {% if rows %}
    <table>
      <thead>
        <tr>
          <th>#</th><th>{{ t('col_participant') }}</th>
          {% if view == 'all' %}
            <th>{{ t('col_rank') }}</th><th>{{ t('col_contests') }}</th><th>{{ t('col_penalties') }}</th><th>{{ t('col_change') }}</th>
          {% else %}
            <th>{{ t('col_points') }}</th><th>{{ t('col_rank') }}</th>
          {% endif %}
        </tr>
      </thead>
      <tbody>
        {% for r in rows %}
        <tr>
          <td class="pos pos-{{ loop.index }}">{{ loop.index }}</td>
          <td class="strong"><a class="plain" href="/history?participant={{ r.id }}">{{ r.name }}</a></td>
          {% if view == 'all' %}
            <td class="num">{{ r.rank }}</td>
            <td class="muted">{{ r.contests }}</td>
            <td class="{{ 'neg-text' if r.penalties else 'muted' }}">{{ r.penalties }}</td>
            <td>{{ delta(r.change) }}</td>
          {% else %}
            <td>{{ delta(r.points) }}</td>
            <td class="num">{{ r.rank }}</td>
          {% endif %}
        </tr>
        {% endfor %}
      </tbody>
    </table>
    {% else %}
      <p class="empty">{{ t('no_participants') }}</p>
    {% endif %}
  </div>

  <section class="card log-card">
    <div class="row-between">
      <h2>{{ t('recent_changes') }}</h2>
      <a href="/history">{{ t('see_all') }}</a>
    </div>
    {% if events %}
      <ul class="events">{% for e in events %}{{ event_row(e) }}{% endfor %}</ul>
    {% else %}
      <p class="empty">{{ t('no_events') }}</p>
    {% endif %}
  </section>
</main>

<aside class="side">
  {% if is_admin %}
  <section class="card">
    <h2>{{ t('adjust_rank') }}</h2>
    {% if all_participants %}
    <form method="post" action="/admin/rank" class="form">
      <label for="adj-p">{{ t('participant') }}</label>
      <select id="adj-p" name="participant_id" required>
        {% for p in all_participants %}<option value="{{ p.id }}">{{ p.name }} ({{ p.rank }})</option>{% endfor %}
      </select>
      <label for="adj-pts">{{ t('points') }}</label>
      <input id="adj-pts" name="points" type="number" min="1" step="1" value="50" required>
      <label for="adj-reason">{{ t('reason') }}</label>
      <input id="adj-reason" name="reason" maxlength="200" placeholder="{{ t('reason_ph') }}">
      <label for="adj-comp">{{ t('competition_opt') }}</label>
      <select id="adj-comp" name="competition_id">
        <option value="0">{{ t('none') }}</option>
        {% for c in competitions %}<option value="{{ c.id }}">{{ c.name }}</option>{% endfor %}
      </select>
      <div class="btnrow">
        <button class="btn success" type="submit" name="action" value="award">{{ t('add_rank') }}</button>
        <button class="btn danger" type="submit" name="action" value="penalty">{{ t('penalty') }}</button>
      </div>
    </form>
    {% else %}
      <p class="muted">{{ t('no_participants') }}</p>
    {% endif %}
  </section>
  <section class="card">
    <h2>{{ t('add_participant') }}</h2>
    <form method="post" action="/admin/participants" class="form">
      <label for="np-name">{{ t('name') }}</label>
      <input id="np-name" name="name" maxlength="80" required>
      <label for="np-rank">{{ t('start_rank') }}</label>
      <input id="np-rank" name="rank" type="number" min="0" step="1" value="1000" required>
      <button class="btn primary" type="submit">{{ t('add') }}</button>
    </form>
  </section>
  {% else %}
  <section class="card">
    <h2>{{ t('admin') }}</h2>
    <p class="muted">{{ t('admin_hint') }}</p>
    <a class="btn primary" href="/login">{{ t('login') }}</a>
  </section>
  {% endif %}

  <section class="card">
    <div class="row-between">
      <h2>{{ t('competitions') }}</h2>
      <a href="/competitions">{{ t('see_all') }}</a>
    </div>
    {% if competitions %}
    <ul class="complist">
      {% for c in competitions[:5] %}
      <li>
        <a class="plain" href="/competitions/{{ c.id }}">
          <span class="strong">{{ c.name }}</span>
          <span class="muted small">{{ c.range_label }} · {{ c.entry_count }} {{ t('joined') }}</span>
        </a>
        {{ badge(c.status) }}
      </li>
      {% endfor %}
    </ul>
    {% else %}
      <p class="empty">{{ t('no_competitions') }}</p>
    {% endif %}
  </section>
</aside>
</div>
{% endblock %}
"""

COMPETITIONS = r"""{% extends "base.html" %}
{% from "macros.html" import badge with context %}
{% block title %}{{ t('nav_competitions') }}{% endblock %}
{% block content %}
<div class="layout">
<main class="main">
  <h1>{{ t('all_competitions') }}</h1>
  {% if competitions %}
  <div class="cardgrid">
    {% for c in competitions %}
    <a class="card compcard plain" href="/competitions/{{ c.id }}">
      {{ badge(c.status) }}
      <span class="strong big">{{ c.name }}</span>
      <span class="muted small">{{ t('rank_range') }}: {{ c.range_label }}</span>
      <span class="muted small">{% if c.starts_at %}{{ c.starts_at }} · {% endif %}{{ c.entry_count }} {{ t('joined') }}</span>
    </a>
    {% endfor %}
  </div>
  {% else %}
    <p class="empty card">{{ t('no_competitions') }}</p>
  {% endif %}
</main>
{% if is_admin %}
<aside class="side">
  <section class="card">
    <h2>{{ t('new_competition') }}</h2>
    <form method="post" action="/admin/competitions" class="form">
      <label for="c-name">{{ t('name') }}</label>
      <input id="c-name" name="name" maxlength="120" required>
      <label for="c-desc">{{ t('description') }}</label>
      <textarea id="c-desc" name="description" rows="3" maxlength="1000"></textarea>
      <label for="c-start">{{ t('starts_at') }}</label>
      <input id="c-start" name="starts_at" type="datetime-local">
      <div class="two">
        <div><label for="c-min">{{ t('min_rank') }}</label><input id="c-min" name="min_rank" type="number" min="0" value="0"></div>
        <div><label for="c-max">{{ t('max_rank') }}</label><input id="c-max" name="max_rank" type="number" min="0" value="0"></div>
      </div>
      <label>{{ t('prizes') }}</label>
      <div class="three">
        <input aria-label="1" name="prize_1" type="number" min="0" value="100">
        <input aria-label="2" name="prize_2" type="number" min="0" value="60">
        <input aria-label="3" name="prize_3" type="number" min="0" value="30">
      </div>
      <button class="btn primary" type="submit">{{ t('create') }}</button>
    </form>
  </section>
</aside>
{% endif %}
</div>
{% endblock %}
"""

COMPETITION = r"""{% extends "base.html" %}
{% from "macros.html" import badge, delta, event_row with context %}
{% block title %}{{ comp.name }}{% endblock %}
{% block content %}
<p><a href="/competitions">{{ t('back') }}</a></p>
<section class="hero">
  <div class="hero-main">
    {{ badge(comp.status) }}
    <h1>{{ comp.name }}</h1>
    {% if comp.description %}<p class="hero-desc">{{ comp.description }}</p>{% endif %}
    <p class="hero-meta">
      {{ t('rank_range') }}: {{ comp.range_label }}
      · {{ t('prizes') }}: +{{ comp.prize_1 }} / +{{ comp.prize_2 }} / +{{ comp.prize_3 }}
      {% if comp.starts_at %} · {{ comp.starts_at }}{% endif %}
    </p>
  </div>
  {% if is_admin %}
  <form method="post" action="/admin/competitions/{{ comp.id }}/status" class="hero-form">
    <label for="st">{{ t('status') }}</label>
    <select id="st" name="status">
      {% for s in ['upcoming', 'live', 'ended'] %}<option value="{{ s }}" {{ 'selected' if comp.status == s }}>{{ t('status_' ~ s) }}</option>{% endfor %}
    </select>
    <button class="btn light" type="submit">{{ t('save') }}</button>
  </form>
  {% endif %}
</section>

<div class="layout">
<main class="main">
  <section class="card table-wrap">
    <h2 class="pad">{{ t('entries') }} ({{ entries|length }})</h2>
    {% if entries %}
    <table>
      <thead><tr><th>{{ t('place') }}</th><th>{{ t('col_participant') }}</th><th>{{ t('col_rank') }}</th><th>{{ t('col_points') }}</th></tr></thead>
      <tbody>
      {% for e in entries %}
        <tr>
          <td class="pos pos-{{ e.place }}">{{ e.place if e.place else '—' }}</td>
          <td class="strong">{{ e.name }}</td>
          <td class="num">{{ e.rank }}</td>
          <td>{{ delta(e.points) }}</td>
        </tr>
      {% endfor %}
      </tbody>
    </table>
    {% else %}
      <p class="empty">{{ t('no_entries') }}</p>
    {% endif %}
  </section>
  <section class="card log-card">
    <h2>{{ t('nav_history') }}</h2>
    {% if events %}<ul class="events">{% for e in events %}{{ event_row(e) }}{% endfor %}</ul>
    {% else %}<p class="empty">{{ t('no_events') }}</p>{% endif %}
  </section>
</main>
{% if is_admin %}
<aside class="side">
  <section class="card">
    <h2>{{ t('add_to_comp') }}</h2>
    {% if eligible %}
    <form method="post" action="/admin/competitions/{{ comp.id }}/entries" class="form">
      <label for="en-p">{{ t('participant') }}</label>
      <select id="en-p" name="participant_id">
        {% for p in eligible %}<option value="{{ p.id }}">{{ p.name }} ({{ p.rank }})</option>{% endfor %}
      </select>
      <button class="btn primary" type="submit">{{ t('add') }}</button>
    </form>
    {% endif %}
    <p class="muted small">{{ t('eligible_only') }}</p>
  </section>
  {% if entries %}
  <section class="card">
    <h2>{{ t('award_place') }}</h2>
    <form method="post" action="/admin/competitions/{{ comp.id }}/place" class="form">
      <label for="pl-p">{{ t('participant') }}</label>
      <select id="pl-p" name="participant_id">
        {% for e in entries %}<option value="{{ e.participant_id }}">{{ e.name }}</option>{% endfor %}
      </select>
      <label for="pl-n">{{ t('place') }}</label>
      <input id="pl-n" name="place" type="number" min="1" step="1" value="1" required>
      <button class="btn success" type="submit">{{ t('save') }}</button>
    </form>
    <p class="muted small">{{ t('award_hint') }}</p>
  </section>
  {% endif %}
</aside>
{% endif %}
</div>
{% endblock %}
"""

HISTORY = r"""{% extends "base.html" %}
{% from "macros.html" import event_row with context %}
{% block title %}{{ t('history_title') }}{% endblock %}
{% block content %}
<div class="narrow">
  <div><h1>{{ t('history_title') }}</h1>
  <p class="muted lead">{{ t('history_sub') }}</p></div>
  <form method="get" action="/history" class="tabs">
    <label class="sr-only" for="hp">{{ t('filter') }}</label>
    <select id="hp" name="participant" class="pill-select" onchange="this.form.submit()">
      <option value="">{{ t('all_participants') }}</option>
      {% for p in all_participants %}<option value="{{ p.id }}" {{ 'selected' if participant_id == p.id }}>{{ p.name }}</option>{% endfor %}
    </select>
    <noscript><button type="submit">OK</button></noscript>
  </form>
  <section class="card log-card">
    {% if events %}<ul class="events">{% for e in events %}{{ event_row(e) }}{% endfor %}</ul>
    {% else %}<p class="empty">{{ t('no_events') }}</p>{% endif %}
  </section>
</div>
{% endblock %}
"""

LOGIN = r"""{% extends "base.html" %}
{% block title %}{{ t('login_title') }}{% endblock %}
{% block content %}
<div class="narrow small-w">
  <section class="card">
    <h1>{{ t('login_title') }}</h1>
    {% if error %}<p class="neg-text" role="alert">{{ error }}</p>{% endif %}
    <form method="post" action="/login" class="form">
      <label for="pw">{{ t('password') }}</label>
      <input id="pw" name="password" type="password" autocomplete="current-password" required autofocus>
      <button class="btn primary" type="submit">{{ t('login') }}</button>
    </form>
  </section>
</div>
{% endblock %}
"""

PASSWORD = r"""{% extends "base.html" %}
{% block title %}{{ t('change_password') }}{% endblock %}
{% block content %}
<div class="narrow small-w">
  <section class="card">
    <h1>{{ t('set_password') if first else t('change_password') }}</h1>
    {% if first %}<p class="muted">{{ t('first_login_hint') }}</p>{% endif %}
    {% if error %}<p class="neg-text" role="alert">{{ error }}</p>{% endif %}
    <form method="post" action="/admin/password" class="form">
      <input type="hidden" name="first" value="{{ '1' if first else '0' }}">
      <label for="np1">{{ t('new_password') }}</label>
      <input id="np1" name="new_password" type="password" minlength="8" autocomplete="new-password" required autofocus>
      <label for="np2">{{ t('confirm_password') }}</label>
      <input id="np2" name="confirm_password" type="password" minlength="8" autocomplete="new-password" required>
      <button class="btn primary" type="submit">{{ t('save') }}</button>
    </form>
  </section>
</div>
{% endblock %}
"""

NOT_FOUND = r"""{% extends "base.html" %}
{% block title %}404{% endblock %}
{% block content %}
<div class="narrow"><h1>404</h1><p class="muted">{{ t('not_found') }}</p><p><a href="/">{{ t('nav_leaderboard') }}</a></p></div>
{% endblock %}
"""

TEMPLATES = {
    "base.html": BASE,
    "macros.html": STATUS_BADGE,
    "leaderboard.html": LEADERBOARD,
    "competitions.html": COMPETITIONS,
    "competition.html": COMPETITION,
    "history.html": HISTORY,
    "login.html": LOGIN,
    "password.html": PASSWORD,
    "404.html": NOT_FOUND,
}
