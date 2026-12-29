#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Сборщик HTML-документа пакета ролика.

    python build-doc.py <doc.json> [-o out.html] [-t template.html]

Схема doc.json описана в references/dokument.md.
Всё собирается в память и пишется одним куском (см. Р20 в grabli.md):
пустышка на диске вместо документа не появляется даже при ошибке.
"""

import argparse
import html
import json
import os
import sys


# ---------------------------------------------------------------- helpers

def esc(x):
    return html.escape("" if x is None else str(x), quote=True)


def chip(label, value):
    if not value:
        return ""
    return '<span class="chip">%s <b>%s</b></span>' % (esc(label), esc(value))


def prompt_block(tag, cls, text, collapsed=False):
    """Блок промпта с кнопкой Copy и счётчиком символов."""
    if not text:
        return ""
    text = text.rstrip()
    return (
        '<div class="pb%s">'
        '<div class="pl"><span class="tag %s">%s</span>'
        '<span class="right"><span class="chars">%d зн.</span>'
        '<button class="cp">Copy</button></span></div>'
        '<pre>%s</pre></div>'
    ) % (" collapsed" if collapsed else "", cls, esc(tag), len(text), esc(text))


def spec(label, value):
    if not value:
        return ""
    return '<span class="spec">%s <b>%s</b></span>' % (esc(label), esc(value))


def section(title, body):
    if not body.strip():
        return ""
    return '<section><h2>%s</h2>%s</section>' % (esc(title), body)


# ---------------------------------------------------------------- blocks

def build_script(d):
    out = []
    log = d.get("logline")
    if log:
        out.append('<div class="card"><h3>Логлайн</h3><div>%s</div></div>' % esc(log))

    hook = d.get("hook") or {}
    if hook:
        rows = []
        for k, lab in (("frame", "Кадр"), ("title", "Титр"), ("line", "Фраза")):
            if hook.get(k):
                rows.append("<tr><th>%s</th><td>%s</td></tr>" % (esc(lab), esc(hook[k])))
        if rows:
            out.append('<div class="card"><h3>Хук — три слоя</h3><table>%s</table></div>'
                       % "".join(rows))

    beats = d.get("beats") or []
    if beats:
        rows = []
        for b in beats:
            rows.append(
                '<div class="beat"><div class="t">%s</div>'
                '<div class="lk">%s</div><div>%s</div></div>'
                % (esc(b.get("t", "")), esc(b.get("link", "")), esc(b.get("text", "")))
            )
        out.append('<div class="card"><h3>Биты</h3>%s'
                   '<div class="note">Связка между битами — «но» или «поэтому». '
                   '«И потом» означает, что сцена мертва.</div></div>' % "".join(rows))

    r = d.get("retention") or {}
    if r:
        rows = []
        for k, lab in (("loop_frame", "Петля кадра"),
                       ("loop_detail", "Петля детали"),
                       ("loop_series", "Петля серии")):
            if r.get(k):
                rows.append("<tr><th>%s</th><td>%s</td></tr>" % (esc(lab), esc(r[k])))
        if rows:
            out.append('<div class="card"><h3>Дизайн удержания</h3><table>%s</table></div>'
                       % "".join(rows))

    gate = d.get("gate")
    if gate:
        out.append('<details><summary>Гейт драматургии</summary><pre>%s</pre></details>'
                   % esc(gate.rstrip()))
    return "".join(out)


def build_elements(d):
    els = d.get("elements") or []
    if not els:
        return ""
    head = ("<tr><th>@tag</th><th>Файл</th><th>Что берём</th><th>Что ИСКЛЮЧАЕМ</th>"
            "<th>Постоянное</th><th>Переменное</th><th>Шоты</th></tr>")
    rows = []
    for e in els:
        rows.append(
            "<tr><td><code>%s</code></td><td><code>%s</code></td><td>%s</td>"
            "<td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (esc(e.get("tag", "")), esc(e.get("file", "")), esc(e.get("take", "")),
               esc(e.get("exclude", "")), esc(e.get("const", "")),
               esc(e.get("var", "")), esc(e.get("shots", "")))
        )
    note = ('<div class="note warn">Колонки «что исключаем» и «переменное» — обязательные. '
            'Референс сильнее прозы: незаявленное переменное свойство модель возьмёт с листа '
            'и молча сломает непрерывность.</div>')
    return '<div class="card"><table>%s%s</table>%s</div>' % (head, "".join(rows), note)


def build_style(d):
    s = d.get("style_lock") or {}
    out = []
    if s.get("name"):
        out.append('<div class="card"><h3>%s</h3>%s</div>'
                   % (esc(s["name"]), esc(s.get("note", ""))))
    if s.get("frame"):
        out.append(prompt_block("STYLE LOCK · под кадр", "img", s["frame"]))
    if s.get("clip"):
        out.append(prompt_block("STYLE LOCK · под клип", "v25", s["clip"]))
    if s.get("palette"):
        out.append('<div class="card"><h3>Палитра 60:30:10</h3><div>%s</div></div>'
                   % esc(s["palette"]))
    return "".join(out)


def build_boards(d):
    boards = d.get("boards") or []
    if not boards:
        return ""
    out = []
    for b in boards:
        title = "Лист %s · панели %s" % (b.get("id", "?"), b.get("panels", "?"))
        out.append('<div class="card" style="padding:0;overflow:hidden">'
                   '<div style="padding:14px 19px 4px"><h3 style="margin:0">%s</h3>'
                   '<div class="note">%s</div></div>%s</div>'
                   % (esc(title), esc(b.get("note", "")),
                      prompt_block("GPT IMAGE · storyboard sheet", "img", b.get("prompt", ""))))
    out.append('<div class="note warn">Лист — гейт, а не ассет. В производство идут '
               'отдельные кейфреймы. Лист подаётся в Seedance только там, где шот '
               'намеренно оставлен модели; для строгого следования — отдельные картинки '
               'и первая строка «Use Images 1 to N in order as keyframes.»</div>')
    return "".join(out)


def build_shots(d):
    shots = d.get("shots") or []
    if not shots:
        return ""
    out = []
    for s in shots:
        n = str(s.get("n", "?"))
        specs = "".join([
            spec("Крупность", s.get("size")),
            spec("Камера", s.get("camera")),
            spec("Эффект", s.get("fx")),
            spec("Звук", s.get("sound")),
            spec("Модель", s.get("model")),
        ])
        blocks = "".join([
            prompt_block("Кейфрейм · первый кадр", "img", s.get("kf_first"), collapsed=True),
            prompt_block("Кейфрейм · последний кадр", "img", s.get("kf_last"), collapsed=True),
            prompt_block("SEEDANCE 2.5", "v25", s.get("p25")),
            prompt_block("SEEDANCE 2.0", "v20", s.get("p20"), collapsed=True),
        ])
        out.append(
            '<div class="shot"><div class="shot-h">'
            '<input type="checkbox" data-shot="%s">'
            '<div class="shot-n">%s</div>'
            '<div class="shot-b"><div class="shot-d">%s</div>'
            '<div class="specs">%s</div></div>'
            '<div class="shot-t">%s</div>'
            '</div>%s</div>'
            % (esc(n), esc(n), esc(s.get("desc", "")), specs,
               esc(s.get("dur", "")), blocks)
        )
    return "".join(out)


def build_sound(d):
    snd = d.get("sound") or {}
    out = []
    if snd.get("sfx_plan"):
        out.append('<div class="card"><h3>План фоли и эмбиенса</h3><pre style="padding:12px 0">%s</pre>'
                   '<div class="note">Ничего не звучит, что не двигалось. '
                   'Один продуктовый звук на весь ролик.</div></div>'
                   % esc(snd["sfx_plan"].rstrip()))
    suno = snd.get("suno") or {}
    if suno:
        out.append(prompt_block("SUNO · STYLE", "v25", suno.get("style")))
        out.append(prompt_block("SUNO · LYRICS", "v25", suno.get("lyrics")))
        out.append(prompt_block("SUNO · EXCLUDE", "v25", suno.get("exclude")))
        out.append('<div class="note warn">Точный хронометраж у Suno заказать нельзя: '
                   'слайдер Duration задаёт цель, а не ограничение, а мета-теги длительностью '
                   'не управляют. Музыка берётся с запасом и режется под таймлайн.</div>')
    return "".join(out)


def build_qa(d):
    qa = d.get("qa") or []
    if not qa:
        return ""
    items = "".join("<li>%s</li>" % esc(x) for x in qa)
    return '<div class="card"><ul class="qa">%s</ul></div>' % items


# ---------------------------------------------------------------- main

def build(d, template):
    title = d.get("project") or "Без названия"
    slug = d.get("slug") or "".join(
        c if c.isalnum() or c in "-_" else "-" for c in title.lower())[:60]

    meta = "".join([
        chip("Клиент", d.get("client")),
        chip("Формат", d.get("format")),
        chip("Хронометраж", d.get("duration")),
        chip("Площадка", d.get("platform")),
        chip("Шотов", len(d.get("shots") or []) or None),
        chip("Дата", d.get("date")),
    ])

    body = "".join([
        section("Сценарий", build_script(d)),
        section("Элементы", build_elements(d)),
        section("Стиль", build_style(d)),
        section("Листы раскадровки", build_boards(d)),
        section("Шоты — кейфреймы и промпты анимации", build_shots(d)),
        section("Звук и музыка", build_sound(d)),
        section("Приёмка", build_qa(d)),
    ])

    footer = ("Собрано скиллом seedance-studio. Генерация не запускалась — "
              "это пачка промптов. Источник правды — папка проекта на диске.")

    out = template
    for k, v in (("{{TITLE}}", esc(title)),
                 ("{{SUBTITLE}}", esc(d.get("subtitle") or "Пакет продакшна · Seedance 2.5 / 2.0")),
                 ("{{META}}", meta),
                 ("{{BODY}}", body),
                 ("{{SLUG}}", esc(slug)),
                 ("{{FOOTER}}", esc(footer))):
        out = out.replace(k, v)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("doc", help="путь к doc.json")
    ap.add_argument("-o", "--out", help="выходной .html")
    ap.add_argument("-t", "--template", help="шаблон .html")
    a = ap.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    tpl_path = a.template or os.path.join(here, "..", "assets", "shotlist-template.html")

    with open(a.doc, encoding="utf-8") as f:
        d = json.load(f)
    with open(tpl_path, encoding="utf-8") as f:
        template = f.read()

    rendered = build(d, template)          # всё в память

    out = a.out or os.path.splitext(a.doc)[0] + ".html"
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(rendered)                  # и только теперь пишем

    n = len(d.get("shots") or [])
    print("OK: %s  (%d шотов, %d знаков)" % (out, n, len(rendered)))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("ОШИБКА: %s" % e, file=sys.stderr)
        sys.exit(1)
