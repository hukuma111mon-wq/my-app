import os, json, random, webbrowser
from datetime import datetime
from kivy.app import App
from kivy.metrics import dp, sp
from kivy.core.clipboard import Clipboard
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.image import Image
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.popup import Popup
from kivy.graphics import Color, RoundedRectangle, Line, StencilPush, StencilUse, StencilUnUse, StencilPop
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.core.window import Window

Window.clearcolor = (0.045, 0.05, 0.068, 1)
DATA_FILE = "tm_fst_data.json"

USERS = {
    "Hukuma": {"password": "1986", "role": "Администратор", "id": "14829304"},
    "admin_sk": {"password": "0000", "role": "Заместитель", "id": "59302811"}
}

DEPUTIES = [
    {"nick": "Shadow_King", "id": "ID: 14829304", "role": "Главный зам"},
    {"nick": "Viper_SO2", "id": "ID: 59302811", "role": "Зам по КВ"},
]

PLAYERS = [
    {"nick": "SniperPro", "id": "ID: 84920193", "role": "Снайпер"},
    {"nick": "RushB_Master", "id": "ID: 39201847", "role": "Штурмовик"},
    {"nick": "Ghost_Rider", "id": "ID: 74839201", "role": "Опорник"},
    {"nick": "Fury_Ace", "id": "ID: 10293847", "role": "Игрок"},
]

CLAN_LINKS = [
    {"name": "Telegram чат", "url": "https://t.me"},
    {"name": "Discord клана", "url": "https://discord.com"},
]

CLAN_INFO = {
    "rules": "1. Возраст от 14 лет и наличие микрофона.\n2. Адекватность, без токсичности к соклановцам.\n3. Обязательный актив на КВ и тренировках."
}

BANS = []
LOGIN_HISTORY = [
    {"login": "admin_sk", "user_id": "59302811", "status": "pending", "code": ""}
]
ACTION_LOGS = []
SESSION = {"user": "", "name": ""}

def save_all_data():
    try:
        data = {
            "users": USERS,
            "deputies": DEPUTIES,
            "players": PLAYERS,
            "links": CLAN_LINKS,
            "info": CLAN_INFO,
            "bans": BANS,
            "history": LOGIN_HISTORY,
            "logs": ACTION_LOGS,
            "session": SESSION
        }
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def load_all_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if "users" in data:
                USERS.clear()
                USERS.update(data["users"])
            DEPUTIES[:] = data.get("deputies", DEPUTIES)
            PLAYERS[:] = data.get("players", PLAYERS)
            CLAN_LINKS[:] = data.get("links", CLAN_LINKS)
            CLAN_INFO.update(data.get("info", {}))
            BANS[:] = data.get("bans", BANS)
            LOGIN_HISTORY[:] = data.get("history", LOGIN_HISTORY)
            ACTION_LOGS[:] = data.get("logs", ACTION_LOGS)
            SESSION.update(data.get("session", {}))
        except Exception:
            pass

load_all_data()

def add_glass(widget, color=(1, 1, 1, 0.06), border_color=(1, 1, 1, 0.16), radius=14):
    with widget.canvas.before:
        Color(*color)
        r = dp(radius)
        rect = RoundedRectangle(pos=widget.pos, size=widget.size, radius=[r])
        Color(*border_color)
        line = Line(rounded_rectangle=(widget.x, widget.y, widget.width, widget.height, r), width=1.05)
    def update(w, *args):
        rect.pos, rect.size = w.pos, w.size
        line.rounded_rectangle = (w.x, w.y, w.width, w.height, r)
    widget.bind(pos=update, size=update)

def make_hamburger(callback):
    btn = Button(size_hint_x=None, width=dp(48), background_color=(0, 0, 0, 0))
    btn.bind(on_release=callback)
    def draw_lines(w, *args):
        w.canvas.after.clear()
        with w.canvas.after:
            Color(1, 1, 1, 1)
            for offset in (-8, 0, 8):
                RoundedRectangle(pos=(w.center_x - dp(12), w.center_y + dp(offset) - dp(1.5)), size=(dp(24), dp(3)), radius=[dp(2)])
    btn.bind(pos=draw_lines, size=draw_lines)
    return btn

def make_arrow_btn(callback, direction="left", w_dp=44, h_dp=44):
    btn = Button(size_hint=(None, None), size=(dp(w_dp), dp(h_dp)), background_color=(0, 0, 0, 0))
    is_right = (direction == "right")
    add_glass(btn, (1, 0.55, 0, 0.22) if is_right else (1, 1, 1, 0.07), (1, 0.55, 0, 0.55) if is_right else (1, 1, 1, 0.22), radius=14)
    btn.bind(on_release=callback)
    def draw_arrow(w, *args):
        w.canvas.after.clear()
        with w.canvas.after:
            Color(1, 0.7, 0.2, 1) if is_right else Color(1, 1, 1, 0.95)
            Line(points=[w.center_x - dp(7), w.center_y, w.center_x + dp(7), w.center_y], width=1.8)
            if is_right:
                Line(points=[w.center_x + dp(1), w.center_y + dp(6), w.center_x + dp(7), w.center_y, w.center_x + dp(1), w.center_y - dp(6)], width=1.8)
            else:
                Line(points=[w.center_x - dp(1), w.center_y + dp(5), w.center_x - dp(6), w.center_y, w.center_x - dp(1), w.center_y - dp(5)], width=1.6)
    btn.bind(pos=draw_arrow, size=draw_arrow)
    return btn
class ClanApp(App):
    def build(self):
        self.title = "TM_FST"
        self.root = FloatLayout()
        self.current_user = SESSION.get("user", "") if SESSION.get("user") in USERS else None
        self.display_name = SESSION.get("name", "")
        self.admin_folder = None
        self.edit_link_idx = None
        self.rules_open = False
        self.logo_path = self.load_logo_path()
        self.show_splash()
        return self.root

    def add_log(self, text):
        actor = self.display_name if self.display_name else (self.current_user or "Система")
        ts = datetime.now().strftime("%d.%m %H:%M")
        ACTION_LOGS.append({"time": ts, "actor": actor, "text": text})
        save_all_data()

    def animate_page(self, widget, slide_from=0.08):
        widget.opacity = 0
        widget.pos_hint = {'x': slide_from, 'y': 0}
        self.root.add_widget(widget)
        Animation(opacity=1, pos_hint={'x': 0, 'y': 0}, duration=0.26, t='out_quad').start(widget)

    def load_logo_path(self):
        if os.path.exists("saved_logo.txt"):
            with open("saved_logo.txt", "r", encoding="utf-8") as f:
                p = f.read().strip()
                if os.path.exists(p):
                    return p
        return ""

    def show_splash(self):
        self.root.clear_widgets()
        splash = FloatLayout()

        logo_box = FloatLayout(size_hint=(None, None), size=(dp(20), dp(20)), pos_hint={'center_x': 0.5, 'center_y': 0.58}, opacity=0)
        with logo_box.canvas.before:
            StencilPush()
            self.mask = RoundedRectangle(pos=logo_box.pos, size=logo_box.size, radius=[dp(28)])
            StencilUse()
        with logo_box.canvas.after:
            StencilUnUse()
            StencilPop()
        logo_box.bind(pos=lambda w, v: setattr(self.mask, 'pos', v), size=lambda w, v: setattr(self.mask, 'size', v))

        if self.logo_path:
            img = Image(source=self.logo_path, allow_stretch=True, keep_ratio=False, size_hint=(1, 1), pos_hint={'x': 0, 'y': 0})
            logo_box.add_widget(img)
        else:
            add_glass(logo_box, (1, 1, 1, 0.08), (1, 1, 1, 0.25), radius=28)
            logo_box.add_widget(Label(text="TM_FST", bold=True, font_size=sp(26), pos_hint={'center_x': 0.5, 'center_y': 0.5}))

        title_lbl = Label(text="TM[color=#ff2a2a]_FST[/color]", markup=True, font_size=sp(30), bold=True, pos_hint={'center_x': 0.5, 'center_y': 0.28}, opacity=0)

        splash.add_widget(logo_box)
        splash.add_widget(title_lbl)
        self.root.add_widget(splash)

        Animation(size=(dp(190), dp(190)), opacity=1, duration=0.8, t='out_back').start(logo_box)
        Clock.schedule_once(lambda dt: Animation(opacity=1, pos_hint={'center_x': 0.5, 'center_y': 0.35}, duration=0.6, t='out_quad').start(title_lbl), 0.7)
        Clock.schedule_once(lambda dt: self.show_home(), 2.8)

    def toggle_rules(self, instance):
        self.rules_open = not self.rules_open
        self.show_home(animate=False)

    def handle_admin_entry(self, instance):
        if self.current_user and self.current_user in USERS:
            self.admin_folder = None
            self.show_panel()
        else:
            self.show_login()
    def show_home(self, animate=True):
        self.root.clear_widgets()
        main = BoxLayout(orientation='vertical', padding=dp(14), spacing=dp(10))

        header = BoxLayout(size_hint_y=None, height=dp(64), padding=[dp(8), 0])
        add_glass(header, (1, 1, 1, 0.06), (1, 1, 1, 0.20), radius=16)

        menu_btn = make_hamburger(lambda x: self.toggle_drawer(True))
        title = Label(text="TM[color=#ff2a2a]_FST[/color]", markup=True, font_size=sp(22), bold=True, halign='center')
        spacer = Label(size_hint_x=None, width=dp(48))

        header.add_widget(menu_btn)
        header.add_widget(title)
        header.add_widget(spacer)
        main.add_widget(header)

        scroll = ScrollView()
        content = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(10), padding=[0, dp(4)])
        content.bind(minimum_height=content.setter('height'))

        total_members = len(DEPUTIES) + len(PLAYERS)
        stat_card = BoxLayout(size_hint_y=None, height=dp(52), padding=[dp(16), 0])
        add_glass(stat_card, (1, 1, 1, 0.05), (1, 0.55, 0, 0.32), radius=14)

        st_left = Label(text="УЧАСТНИКОВ В КЛАНЕ", font_size=sp(13), bold=True, color=(0.8, 0.82, 0.86, 1), halign='left', valign='middle')
        st_left.bind(size=lambda w, v: setattr(w, 'text_size', v))

        st_right = Label(text=str(total_members), font_size=sp(20), bold=True, color=(1, 0.65, 0.1, 1), size_hint_x=None, width=dp(50), halign='right', valign='middle')
        st_right.bind(size=lambda w, v: setattr(w, 'text_size', v))

        stat_card.add_widget(st_left)
        stat_card.add_widget(st_right)
        content.add_widget(stat_card)

        if CLAN_LINKS:
            links_grid = GridLayout(cols=2, size_hint_y=None, spacing=dp(8), row_default_height=dp(44), row_force_default=True)
            links_grid.bind(minimum_height=links_grid.setter('height'))
            for lnk in CLAN_LINKS:
                l_btn = Button(text=lnk['name'], font_size=sp(13), bold=True, background_color=(0,0,0,0), color=(0.95, 0.96, 1, 1))
                add_glass(l_btn, (1, 1, 1, 0.06), (1, 1, 1, 0.2), radius=11)
                l_btn.bind(on_release=lambda x, u=lnk['url']: webbrowser.open(u))
                links_grid.add_widget(l_btn)
            content.add_widget(links_grid)

        rules_box = BoxLayout(orientation='vertical', size_hint_y=None, padding=[dp(14), dp(10)], spacing=dp(6))
        rules_box.bind(minimum_height=rules_box.setter('height'))
        add_glass(rules_box, (1, 1, 1, 0.05), (1, 1, 1, 0.16), radius=12)

        arrow_sym = "▲" if self.rules_open else "▼"
        r_btn = Button(text=f"📜 ПРАВИЛА КЛАНА  {arrow_sym}", font_size=sp(13), bold=True, size_hint_y=None, height=dp(28), background_color=(0,0,0,0), color=(1, 0.6, 0.1, 1), halign='left', valign='middle')
        r_btn.bind(size=lambda w, v: setattr(w, 'text_size', v))
        r_btn.bind(on_release=self.toggle_rules)
        rules_box.add_widget(r_btn)

        if self.rules_open:
            r_txt = Label(text=CLAN_INFO["rules"], font_size=sp(13), color=(0.82, 0.84, 0.88, 1), size_hint_y=None, halign='left', valign='top')
            r_txt.bind(width=lambda w, v: setattr(w, 'text_size', (v, None)), texture_size=lambda w, v: setattr(w, 'height', v[1] + dp(6)))
            rules_box.add_widget(r_txt)
        content.add_widget(rules_box)

        lbl_z = Label(text="ЗАМЕСТИТЕЛИ", color=(1, 0.55, 0, 1), font_size=sp(15), bold=True, size_hint_y=None, height=dp(32), halign='left', valign='middle')
        lbl_z.bind(size=lambda w, v: setattr(w, 'text_size', v))
        content.add_widget(lbl_z)

        for zam in DEPUTIES:
            content.add_widget(self.make_card(zam, is_zam=True))

        lbl_p = Label(text="СОСТАВ ИГРОКОВ", color=(1, 0.55, 0, 1), font_size=sp(15), bold=True, size_hint_y=None, height=dp(34), halign='left', valign='bottom')
        lbl_p.bind(size=lambda w, v: setattr(w, 'text_size', v))
        content.add_widget(lbl_p)

        for p in PLAYERS:
            content.add_widget(self.make_card(p, is_zam=False))

        scroll.add_widget(content)
        main.add_widget(scroll)
        if animate:
            self.animate_page(main, slide_from=-0.06)
        else:
            self.root.add_widget(main)

        self.overlay = Button(background_color=(0, 0, 0, 0.65), size_hint=(1, 1), pos_hint={'x': -2})
        self.overlay.bind(on_release=lambda x: self.toggle_drawer(False))

        self.drawer = BoxLayout(orientation='vertical', size_hint=(0.76, 1), pos_hint={'x': -0.85}, padding=dp(18), spacing=dp(14))
        add_glass(self.drawer, (0.07, 0.08, 0.11, 0.92), (1, 1, 1, 0.22), radius=0)

        d_top = BoxLayout(size_hint_y=None, height=dp(46))
        d_title = Label(text="ДЛЯ ЛИДЕРА/ЗАМА", color=(1, 0.55, 0, 1), bold=True, font_size=sp(15), halign='left', valign='middle')
        d_title.bind(size=lambda w, v: setattr(w, 'text_size', v))
        d_top.add_widget(d_title)

        close_btn = Button(text="X", size_hint_x=None, width=dp(40), background_color=(0,0,0,0), font_size=sp(18), bold=True)
        close_btn.bind(on_release=lambda x: self.toggle_drawer(False))
        d_top.add_widget(close_btn)

        btn_title = "ПАНЕЛЬ АДМИНА" if self.current_user else "ВОЙТИ"
        login_btn = Button(text=btn_title, font_size=sp(15), size_hint_y=None, height=dp(48), background_color=(0,0,0,0), color=(1, 0.65, 0.1, 1), bold=True)
        add_glass(login_btn, (1, 0.55, 0, 0.16), (1, 0.55, 0, 0.45), radius=12)
        login_btn.bind(on_release=self.handle_admin_entry)

        self.drawer.add_widget(d_top)
        self.drawer.add_widget(login_btn)
        self.drawer.add_widget(Label())

        self.root.add_widget(self.overlay)
        self.root.add_widget(self.drawer)

        if not os.path.exists("perms_asked.txt"):
            Clock.schedule_once(lambda dt: self.show_permissions_sheet(), 0.4)

    def show_permissions_sheet(self):
        dim = Button(background_color=(0, 0, 0, 0.55), size_hint=(1, 1))
        sheet = BoxLayout(orientation='vertical', size_hint=(1, None), height=dp(265), pos_hint={'x': 0, 'y': -0.5}, padding=dp(20), spacing=dp(12))
        add_glass(sheet, (0.07, 0.08, 0.11, 0.96), (1, 0.55, 0, 0.45), radius=22)

        t = Label(text="РАЗРЕШЕНИЯ ДЛЯ TM_FST", font_size=sp(17), bold=True, color=(1, 0.65, 0.1, 1), size_hint_y=None, height=dp(30), halign='left', valign='middle')
        t.bind(size=lambda w, v: setattr(w, 'text_size', v))

        desc = Label(text="• Отправка уведомлений (коды входа, анонсы КВ)\n• Доступ к галерее и памяти (установка логотипа)\n• Буфер обмена (копирование ID участников)", font_size=sp(13), color=(0.82, 0.84, 0.88, 1), size_hint_y=None, height=dp(88), halign='left', valign='top')
        desc.bind(size=lambda w, v: setattr(w, 'text_size', v))

        btns = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(10))
        deny = Button(text="Не сейчас", font_size=sp(14), bold=True, background_color=(0,0,0,0), color=(0.75, 0.78, 0.82, 1))
        add_glass(deny, (1, 1, 1, 0.06), (1, 1, 1, 0.18), radius=12)

        allow = Button(text="Разрешить", font_size=sp(14), bold=True, background_color=(0,0,0,0), color=(0.3, 0.95, 0.55, 1))
        add_glass(allow, (0.18, 0.75, 0.35, 0.22), (0.25, 0.9, 0.45, 0.55), radius=12)

        def close_sheet(allowed):
            with open("perms_asked.txt", "w") as f:
                f.write("1" if allowed else "0")
            if allowed:
                try:
                    from android.permissions import request_permissions, Permission
                    request_permissions([Permission.READ_EXTERNAL_STORAGE, Permission.WRITE_EXTERNAL_STORAGE, Permission.POST_NOTIFICATIONS])
                except Exception:
                    pass
            anim = Animation(pos_hint={'x': 0, 'y': -0.5}, duration=0.22)
            anim.bind(on_complete=lambda *a: (self.root.remove_widget(sheet), self.root.remove_widget(dim)))
            anim.start(sheet)

        deny.bind(on_release=lambda x: close_sheet(False))
        allow.bind(on_release=lambda x: close_sheet(True))

        btns.add_widget(deny)
        btns.add_widget(allow)
        sheet.add_widget(t)
        sheet.add_widget(desc)
        sheet.add_widget(btns)
        sheet.add_widget(Label())

        self.root.add_widget(dim)
        self.root.add_widget(sheet)
        Animation(pos_hint={'x': 0, 'y': 0}, duration=0.3, t='out_back').start(sheet)
    def copy_player_id(self, raw_id):
        clean_id = raw_id.replace("ID:", "").strip()
        Clipboard.copy(clean_id)
        toast = Label(text=f"ID {clean_id} скопирован", font_size=sp(13), bold=True, color=(1, 0.7, 0.2, 1), size_hint=(0.68, None), height=dp(40), pos_hint={'center_x': 0.5, 'y': -0.1})
        add_glass(toast, (0.08, 0.10, 0.14, 0.94), (1, 0.55, 0, 0.5), radius=12)
        self.root.add_widget(toast)
        anim = Animation(pos_hint={'center_x': 0.5, 'y': 0.04}, duration=0.22, t='out_back') + Animation(duration=1.1) + Animation(pos_hint={'center_x': 0.5, 'y': -0.1}, opacity=0, duration=0.22)
        anim.bind(on_complete=lambda *a: self.root.remove_widget(toast) if toast.parent else None)
        anim.start(toast)

    def make_card(self, item, is_zam):
        card = BoxLayout(size_hint_y=None, height=dp(68), padding=[dp(14), dp(8)], spacing=dp(10))
        if is_zam:
            add_glass(card, (1, 0.55, 0, 0.08), (1, 0.55, 0, 0.35), radius=14)
        else:
            add_glass(card, (1, 1, 1, 0.05), (1, 1, 1, 0.16), radius=14)

        card.bind(on_touch_down=lambda w, t, pid=item['id']: self.copy_player_id(pid) if w.collide_point(*t.pos) else None)

        info = BoxLayout(orientation='vertical', spacing=dp(2))
        nick_lbl = Label(text=item['nick'], bold=True, font_size=sp(16), halign='left', valign='bottom')
        nick_lbl.bind(size=lambda w, v: setattr(w, 'text_size', v))

        id_lbl = Label(text=f"{item['id']}  [size={int(sp(10))}][color=#ff9933](нажми)[/color][/size]", markup=True, color=(0.65, 0.68, 0.73, 1), font_size=sp(12), halign='left', valign='top')
        id_lbl.bind(size=lambda w, v: setattr(w, 'text_size', v))

        info.add_widget(nick_lbl)
        info.add_widget(id_lbl)

        badge = Label(text=item['role'], size_hint_x=None, width=dp(105), bold=True, font_size=sp(12), color=(1, 0.7, 0.2, 1) if is_zam else (0.9,0.92,0.95,1))
        if is_zam:
            add_glass(badge, (1, 0.55, 0, 0.18), (1, 0.55, 0, 0.45), radius=10)
        else:
            add_glass(badge, (1, 1, 1, 0.07), (1, 1, 1, 0.18), radius=10)

        card.add_widget(info)
        card.add_widget(badge)
        return card

    def toggle_drawer(self, show):
        if show:
            self.overlay.pos_hint = {'x': 0}
            Animation(pos_hint={'x': 0}, duration=0.22).start(self.drawer)
        else:
            self.overlay.pos_hint = {'x': -2}
            Animation(pos_hint={'x': -0.85}, duration=0.22).start(self.drawer)

    def toggle_numpad(self, show):
        if show:
            self.login_in.focus = False
            Animation(pos_hint={'y': 0}, duration=0.25, t='out_quad').start(self.numpad)
        else:
            Animation(pos_hint={'y': -0.55}, duration=0.22, t='in_quad').start(self.numpad)

    def show_login(self, msg="", is_err=True):
        self.root.clear_widgets()
        box = BoxLayout(orientation='vertical', padding=dp(22), spacing=dp(12))

        box.add_widget(Label(text="ВХОД В TM_FST", font_size=sp(22), bold=True, size_hint_y=None, height=dp(50)))
        if msg:
            col = (1, 0.3, 0.3, 1) if is_err else (1, 0.65, 0.1, 1)
            box.add_widget(Label(text=msg, color=col, font_size=sp(14), size_hint_y=None, height=dp(28)))

        l1 = Label(text="ЛОГИН", color=(0.7, 0.72, 0.76, 1), font_size=sp(13), size_hint_y=None, height=dp(24), halign='left', valign='bottom')
        l1.bind(size=lambda w, v: setattr(w, 'text_size', v))
        box.add_widget(l1)

        self.login_in = TextInput(hint_text="Введите логин", multiline=False, size_hint_y=None, height=dp(48), font_size=sp(16), padding=[dp(12), dp(12)], background_normal='', background_color=(1, 1, 1, 0.06), foreground_color=(1,1,1,1))
        add_glass(self.login_in, (1, 1, 1, 0.04), (1, 1, 1, 0.2), radius=10)
        self.login_in.bind(focus=lambda w, val: self.toggle_numpad(False) if val else None)
        box.add_widget(self.login_in)

        l2 = Label(text="ПАРОЛЬ", color=(0.7, 0.72, 0.76, 1), font_size=sp(13), size_hint_y=None, height=dp(24), halign='left', valign='bottom')
        l2.bind(size=lambda w, v: setattr(w, 'text_size', v))
        box.add_widget(l2)

        self.pass_in = TextInput(hint_text="Введите пароль", password=True, readonly=True, multiline=False, size_hint_y=None, height=dp(48), font_size=sp(16), padding=[dp(12), dp(12)], background_normal='', background_color=(1, 1, 1, 0.06), foreground_color=(1,1,1,1))
        add_glass(self.pass_in, (1, 1, 1, 0.04), (1, 0.55, 0, 0.35), radius=10)
        self.pass_in.bind(on_touch_down=lambda w, t: self.toggle_numpad(True) if w.collide_point(*t.pos) else None)
        box.add_widget(self.pass_in)

        wait_lbl = Label(text="Ожидайте код подтверждения", color=(1, 0.6, 0.1, 0.9), font_size=sp(12), size_hint_y=None, height=dp(20), halign='left', valign='top')
        wait_lbl.bind(size=lambda w, v: setattr(w, 'text_size', v))
        box.add_widget(wait_lbl)

        submit = Button(text="ВОЙТИ", font_size=sp(16), size_hint_y=None, height=dp(52), background_color=(0,0,0,0), color=(1, 0.65, 0.1, 1), bold=True)
        add_glass(submit, (1, 0.55, 0, 0.18), (1, 0.55, 0, 0.5), radius=12)
        submit.bind(on_release=self.check_login)
        box.add_widget(submit)

        back = Button(text="Вернуться на главную", font_size=sp(14), size_hint_y=None, height=dp(44), background_color=(0,0,0,0), color=(0.7, 0.72, 0.76, 1))
        back.bind(on_release=lambda x: self.show_home())
        box.add_widget(back)
        box.add_widget(Label())
        self.animate_page(box, slide_from=0.08)

        self.numpad = BoxLayout(orientation='vertical', size_hint=(1, 0.44), pos_hint={'y': -0.55}, padding=[dp(14), dp(10)], spacing=dp(8))
        add_glass(self.numpad, (0.07, 0.08, 0.11, 0.95), (1, 1, 1, 0.22), radius=18)

        np_top = BoxLayout(size_hint_y=None, height=dp(36))
        np_lbl = Label(text="КЛАВИАТУРА ПАРОЛЯ", color=(0.7, 0.72, 0.76, 1), font_size=sp(12), bold=True, halign='left', valign='middle')
        np_lbl.bind(size=lambda w, v: setattr(w, 'text_size', v))
        np_top.add_widget(np_lbl)

        done_btn = Button(text="Готово", font_size=sp(13), size_hint_x=None, width=dp(80), background_color=(0,0,0,0), color=(1, 0.65, 0.1, 1), bold=True)
        add_glass(done_btn, (1, 0.55, 0, 0.15), (1, 0.55, 0, 0.4), radius=8)
        done_btn.bind(on_release=lambda x: self.toggle_numpad(False))
        np_top.add_widget(done_btn)
        self.numpad.add_widget(np_top)

        grid = GridLayout(cols=3, spacing=dp(8))
        for k in ["1", "2", "3", "4", "5", "6", "7", "8", "9", "C", "0", "←"]:
            btn = Button(text=k, font_size=sp(20), bold=True, background_color=(0,0,0,0), color=(1, 0.35, 0.35, 1) if k == "C" else (1, 1, 1, 1))
            add_glass(btn, (1, 1, 1, 0.07), (1, 1, 1, 0.16), radius=12)
            btn.bind(on_release=lambda x, key=k: self.on_num_press(key))
            grid.add_widget(btn)

        self.numpad.add_widget(grid)
        self.root.add_widget(self.numpad)

        approved = next((item for item in reversed(LOGIN_HISTORY) if item['status'] == 'approved'), None)
        if approved:
            self.login_in.text = approved['login']
            Clock.schedule_once(lambda dt: self.show_top_code_banner(approved), 0.25)
    def show_top_code_banner(self, req):
        banner = BoxLayout(orientation='vertical', size_hint=(0.94, None), height=dp(126), pos_hint={'center_x': 0.5, 'top': 1.25}, padding=[dp(16), dp(12)], spacing=dp(10))
        add_glass(banner, (0.08, 0.10, 0.14, 0.96), (1, 0.55, 0, 0.55), radius=16)

        msg = Label(text=f"Администрация подтвердила вход,\nваш код: [b][color=#ff9900]{req['code']}[/color][/b]", markup=True, font_size=sp(14), halign='center', valign='middle')
        msg.bind(size=lambda w, v: setattr(w, 'text_size', v))
        banner.add_widget(msg)

        btns = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        rej = Button(text="Отклонить", font_size=sp(13), bold=True, background_color=(0,0,0,0), color=(1, 0.35, 0.35, 1))
        add_glass(rej, (0.9, 0.15, 0.15, 0.2), (1, 0.25, 0.25, 0.5), radius=10)

        acc = Button(text="Подтвердить", font_size=sp(13), bold=True, background_color=(0,0,0,0), color=(0.3, 0.95, 0.55, 1))
        add_glass(acc, (0.18, 0.75, 0.35, 0.22), (0.25, 0.9, 0.45, 0.55), radius=10)

        def on_reject(x):
            req['status'] = 'rejected'
            save_all_data()
            Animation(pos_hint={'center_x': 0.5, 'top': 1.25}, duration=0.25).start(banner)

        def on_accept(x):
            req['status'] = 'used'
            save_all_data()
            self.pass_in.text = req['code']
            self.current_user = req['login']
            self.show_name_prompt()

        rej.bind(on_release=on_reject)
        acc.bind(on_release=on_accept)
        btns.add_widget(rej)
        btns.add_widget(acc)
        banner.add_widget(btns)

        self.root.add_widget(banner)
        Animation(pos_hint={'center_x': 0.5, 'top': 0.98}, duration=0.32, t='out_back').start(banner)

    def on_num_press(self, key):
        if key == "C": self.pass_in.text = ""
        elif key == "←": self.pass_in.text = self.pass_in.text[:-1]
        else: self.pass_in.text += key

    def show_name_prompt(self):
        self.root.clear_widgets()
        screen = FloatLayout()

        card = BoxLayout(orientation='vertical', size_hint=(0.88, None), height=dp(210), pos_hint={'center_x': 0.5, 'center_y': 0.62}, padding=dp(22), spacing=dp(14))
        add_glass(card, (1, 1, 1, 0.06), (1, 0.55, 0, 0.35), radius=18)

        lbl_t = Label(text="ПРЕДСТАВЬТЕСЬ", font_size=sp(19), bold=True, color=(1, 0.65, 0.1, 1), size_hint_y=None, height=dp(32))
        lbl_s = Label(text="Введите ваше имя (на русском или английском)", font_size=sp(13), color=(0.75, 0.78, 0.82, 1), size_hint_y=None, height=dp(24))

        self.name_in = TextInput(hint_text="Введите имя", multiline=False, size_hint_y=None, height=dp(50), font_size=sp(16), padding=[dp(14), dp(13)], background_normal='', background_color=(1, 1, 1, 0.06), foreground_color=(1,1,1,1))
        add_glass(self.name_in, (1, 1, 1, 0.04), (1, 1, 1, 0.22), radius=12)

        card.add_widget(lbl_t)
        card.add_widget(lbl_s)
        card.add_widget(self.name_in)
        card.add_widget(Label())
        screen.add_widget(card)

        self.side_arrow = make_arrow_btn(self.finish_name_step, direction="right", w_dp=56, h_dp=56)
        self.side_arrow.pos_hint = {'x': 1.05, 'center_y': 0.42}
        screen.add_widget(self.side_arrow)

        def on_name_type(instance, val):
            Animation.cancel_all(self.side_arrow)
            if val.strip():
                Animation(pos_hint={'x': 0.78, 'center_y': 0.42}, duration=0.28, t='out_back').start(self.side_arrow)
            else:
                Animation(pos_hint={'x': 1.05, 'center_y': 0.42}, duration=0.2, t='in_quad').start(self.side_arrow)

        self.name_in.bind(text=on_name_type)
        self.animate_page(screen, slide_from=0.08)

    def finish_name_step(self, instance):
        if self.name_in.text.strip():
            self.display_name = self.name_in.text.strip()
            SESSION["user"] = self.current_user
            SESSION["name"] = self.display_name
            self.add_log("Вошел в панель администрации")
            self.admin_folder = None
            self.show_panel()

    def logout_admin(self, instance):
        self.add_log("Вышел из аккаунта")
        self.current_user = None
        self.display_name = ""
        SESSION["user"] = ""
        SESSION["name"] = ""
        save_all_data()
        self.show_home()

    def check_login(self, instance):
        u = self.login_in.text.strip()
        p = self.pass_in.text.strip()
        if u not in USERS:
            self.show_login("Пользователь не найден!", is_err=True)
            return

        approved_codes = [x['code'] for x in LOGIN_HISTORY if x['login'] == u and x['status'] in ('approved', 'used')]
        if USERS[u]['password'] == p or (p and p in approved_codes):
            self.current_user = u
            self.show_name_prompt()
        elif not p:
            LOGIN_HISTORY.append({"login": u, "user_id": USERS[u]['id'], "status": "pending", "code": ""})
            save_all_data()
            self.show_login("Запрос отправлен! Ожидайте код подтверждения", is_err=False)
        else:
            self.show_login("Неверный пароль или код!", is_err=True)

    def pick_logo(self, instance):
        dim = Button(background_color=(0, 0, 0, 0.65), size_hint=(1, 1))
        sheet = BoxLayout(orientation='vertical', size_hint=(1, 0.78), pos_hint={'x': 0, 'y': -0.85}, padding=dp(16), spacing=dp(10))
        add_glass(sheet, (0.07, 0.08, 0.11, 0.97), (1, 0.55, 0, 0.45), radius=22)

        top_bar = BoxLayout(size_hint_y=None, height=dp(40))
        lbl = Label(text="ВЫБОР ЛОГОТИПА ИЗ ГАЛЕРЕИ", font_size=sp(14), bold=True, color=(1, 0.65, 0.1, 1), halign='left', valign='middle')
        lbl.bind(size=lambda w, v: setattr(w, 'text_size', v))
        close_b = Button(text="✕", size_hint_x=None, width=dp(40), background_color=(0,0,0,0), font_size=sp(18), bold=True)
        top_bar.add_widget(lbl)
        top_bar.add_widget(close_b)

        quick_row = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(6))
        start_dir = "/storage/emulated/0/Pictures" if os.path.exists("/storage/emulated/0/Pictures") else "/storage/emulated/0/"
        fc = FileChooserIconView(path=start_dir, filters=["*.png", "*.jpg", "*.jpeg", "*.webp"])

        for title_d, path_d in [("Галерея", "/storage/emulated/0/Pictures"), ("Камера", "/storage/emulated/0/DCIM"), ("Загрузки", "/storage/emulated/0/Download")]:
            qb = Button(text=title_d, font_size=sp(12), bold=True, background_color=(0,0,0,0), color=(0.9, 0.92, 0.96, 1))
            add_glass(qb, (1, 1, 1, 0.06), (1, 1, 1, 0.18), radius=8)
            qb.bind(on_release=lambda x, p=path_d: setattr(fc, 'path', p) if os.path.exists(p) else None)
            quick_row.add_widget(qb)

        confirm_btn = Button(text="УСТАНОВИТЬ ВЫБРАННОЕ ФОТО", font_size=sp(15), size_hint_y=None, height=dp(48), background_color=(0,0,0,0), color=(0.3, 0.95, 0.55, 1), bold=True)
        add_glass(confirm_btn, (0.18, 0.75, 0.35, 0.22), (0.25, 0.9, 0.45, 0.55), radius=12)

        def close_gallery(refresh=False):
            anim = Animation(pos_hint={'x': 0, 'y': -0.85}, duration=0.22)
            def after_close(*a):
                if sheet.parent: self.root.remove_widget(sheet)
                if dim.parent: self.root.remove_widget(dim)
                if refresh: self.show_panel(animate=False)
            anim.bind(on_complete=after_close)
            anim.start(sheet)

        def on_confirm(x):
            if fc.selection:
                self.logo_path = fc.selection[0]
                with open("saved_logo.txt", "w", encoding="utf-8") as f:
                    f.write(self.logo_path)
                self.add_log("Обновил логотип приложения")
                close_gallery(refresh=True)

        close_b.bind(on_release=lambda x: close_gallery(False))
        dim.bind(on_release=lambda x: close_gallery(False))
        confirm_btn.bind(on_release=on_confirm)

        sheet.add_widget(top_bar)
        sheet.add_widget(quick_row)
        sheet.add_widget(fc)
        sheet.add_widget(confirm_btn)

        self.root.add_widget(dim)
        self.root.add_widget(sheet)
        Animation(pos_hint={'x': 0, 'y': 0}, duration=0.28, t='out_quad').start(sheet)
    def open_folder(self, folder_name):
        self.admin_folder = folder_name
        self.edit_link_idx = None
        self.show_panel()

    def approve_login_req(self, idx):
        if 0 <= idx < len(LOGIN_HISTORY):
            LOGIN_HISTORY[idx]['status'] = 'approved'
            LOGIN_HISTORY[idx]['code'] = str(random.randint(1000, 9999))
            self.add_log(f"Подтвердил вход для {LOGIN_HISTORY[idx]['login']}")
            self.show_panel(animate=False)

    def make_glass_input(self, hint, text="", multiline=False, h=46):
        ti = TextInput(text=text, hint_text=hint, multiline=multiline, font_size=sp(15), padding=[dp(12), dp(12)], size_hint_y=None, height=dp(h), background_normal='', background_color=(1, 1, 1, 0.05), foreground_color=(1,1,1,1))
        add_glass(ti, (1, 1, 1, 0.04), (1, 1, 1, 0.18), radius=10)
        return ti

    def show_panel(self, animate=True):
        self.root.clear_widgets()
        scroll = ScrollView()
        box = BoxLayout(orientation='vertical', padding=dp(14), spacing=dp(12), size_hint_y=None)
        box.bind(minimum_height=box.setter('height'))

        top = BoxLayout(size_hint_y=None, height=dp(64), padding=[dp(12), dp(10)])
        add_glass(top, (1, 1, 1, 0.06), (1, 1, 1, 0.20), radius=16)
        top.add_widget(make_arrow_btn(lambda x: self.show_home()))

        shown_name = self.display_name if self.display_name else self.current_user
        u_lbl = Label(text=f"{shown_name}\n[size={int(sp(12))}][color=#bbbbbb]{USERS[self.current_user]['role']}[/color][/size]", markup=True, font_size=sp(15), bold=True, color=(1, 0.6, 0.1, 1), halign='right', valign='middle')
        u_lbl.bind(size=lambda w, v: setattr(w, 'text_size', v))
        top.add_widget(u_lbl)
        box.add_widget(top)

        if self.admin_folder is None:
            lbl = Label(text="ВЫБЕРИТЕ РАЗДЕЛ", color=(1, 0.55, 0, 1), font_size=sp(15), bold=True, size_hint_y=None, height=dp(32), halign='left', valign='middle')
            lbl.bind(size=lambda w, v: setattr(w, 'text_size', v))
            box.add_widget(lbl)

            pending_cnt = sum(1 for x in LOGIN_HISTORY if x['status'] == 'pending')
            hist_sub = f"Ожидают подтверждения: {pending_cnt}" if pending_cnt else "Запросы и коды доступа"

            folders = [
                ("history", "История входа", hist_sub),
                ("logs", "Журнал действий", f"Записей в журнале: {len(ACTION_LOGS)}"),
                ("accounts", "Управление аккаунтами", "Добавить или удалить доступ зама"),
                ("players", "Управление игроками", "Добавление и удаление состава"),
                ("links", "Управление ссылками", "Добавить, поменять или удалить ссылку"),
                ("bans", "Управление баном", "Выдача бана по ID и разбан"),
                ("app", "Управление приложением", "Логотип и правила TM_FST"),
            ]
            for f_id, f_title, f_sub in folders:
                btn = Button(text=f"[b]{f_title}[/b]\n[size={int(sp(12))}][color=#aaaaaa]{f_sub}[/color][/size]", markup=True, font_size=sp(16), size_hint_y=None, height=dp(70), background_color=(0, 0, 0, 0), halign='left', valign='middle', padding=[dp(18), 0])
                btn.bind(size=lambda w, v: setattr(w, 'text_size', v))
                add_glass(btn, (1, 1, 1, 0.06), (1, 0.55, 0, 0.45) if (f_id == "history" and pending_cnt) else (1, 1, 1, 0.18), radius=14)
                btn.bind(on_release=lambda x, fid=f_id: self.open_folder(fid))
                box.add_widget(btn)

            logout_btn = Button(text="ВЫЙТИ ИЗ АККАУНТА", font_size=sp(14), size_hint_y=None, height=dp(48), background_color=(0,0,0,0), color=(1, 0.35, 0.35, 1), bold=True)
            add_glass(logout_btn, (0.9, 0.15, 0.15, 0.15), (1, 0.25, 0.25, 0.4), radius=12)
            logout_btn.bind(on_release=self.logout_admin)
            box.add_widget(logout_btn)
        else:
            nav_row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(10))
            nav_row.add_widget(make_arrow_btn(lambda x: self.open_folder(None)))

            titles = {
                "history": "ИСТОРИЯ ВХОДА",
                "logs": "ЖУРНАЛ ДЕЙСТВИЙ",
                "accounts": "УПРАВЛЕНИЕ АККАУНТАМИ",
                "players": "УПРАВЛЕНИЕ ИГРОКАМИ",
                "links": "УПРАВЛЕНИЕ ССЫЛКАМИ",
                "bans": "УПРАВЛЕНИЕ БАНОМ",
                "app": "УПРАВЛЕНИЕ ПРИЛОЖЕНИЕМ"
            }
            f_hdr = Label(text=titles[self.admin_folder], color=(1, 0.55, 0, 1), font_size=sp(15), bold=True, halign='left', valign='middle')
            f_hdr.bind(size=lambda w, v: setattr(w, 'text_size', v))
            nav_row.add_widget(f_hdr)
            box.add_widget(nav_row)

            if self.admin_folder == "history":
                if not LOGIN_HISTORY:
                    box.add_widget(Label(text="История входов пуста", color=(0.6, 0.6, 0.6, 1), font_size=sp(14), size_hint_y=None, height=dp(30)))
                for i in range(len(LOGIN_HISTORY) - 1, -1, -1):
                    box.add_widget(self.make_history_row(LOGIN_HISTORY[i], i))

            elif self.admin_folder == "logs":
                if not ACTION_LOGS:
                    box.add_widget(Label(text="Журнал действий пока пуст", color=(0.6, 0.6, 0.6, 1), font_size=sp(14), size_hint_y=None, height=dp(30)))
                for item in reversed(ACTION_LOGS[-40:]):
                    box.add_widget(self.make_log_row(item))

            elif self.admin_folder == "accounts":
                self.acc_login_in = self.make_glass_input("Новый логин")
                self.acc_pass_in = self.make_glass_input("Цифровой пароль (например: 1234)")
                self.acc_id_in = self.make_glass_input("Игровой ID")
                self.acc_role_spin = Spinner(text="Заместитель", values=("Заместитель", "Администратор"), font_size=sp(15), size_hint_y=None, height=dp(46), background_normal='', background_color=(1, 1, 1, 0.08))
                add_glass(self.acc_role_spin, (1, 1, 1, 0.05), (1, 1, 1, 0.18), radius=10)

                add_acc_btn = Button(text="СОЗДАТЬ ДОСТУП", font_size=sp(15), size_hint_y=None, height=dp(48), background_color=(0,0,0,0), color=(0.3, 0.95, 0.55, 1), bold=True)
                add_glass(add_acc_btn, (0.18, 0.75, 0.35, 0.2), (0.25, 0.9, 0.45, 0.5), radius=12)
                add_acc_btn.bind(on_release=self.add_account)

                for w in (self.acc_login_in, self.acc_pass_in, self.acc_id_in, self.acc_role_spin, add_acc_btn):
                    box.add_widget(w)

                box.add_widget(Label(text="АКТИВНЫЕ АККАУНТЫ", color=(1, 0.55, 0, 1), font_size=sp(15), bold=True, size_hint_y=None, height=dp(34)))
                for u_key, u_val in list(USERS.items()):
                    box.add_widget(self.make_account_row(u_key, u_val))

            elif self.admin_folder == "links":
                cur_name = CLAN_LINKS[self.edit_link_idx]['name'] if self.edit_link_idx is not None else ""
                cur_url = CLAN_LINKS[self.edit_link_idx]['url'] if self.edit_link_idx is not None else ""
                self.link_name_in = self.make_glass_input("Название (например: Telegram)", text=cur_name)
                self.link_url_in = self.make_glass_input("Ссылка (например: https://t.me...)", text=cur_url)

                btn_lbl = "СОХРАНИТЬ ИЗМЕНЕНИЯ" if self.edit_link_idx is not None else "ДОБАВИТЬ ССЫЛКУ"
                save_lnk_btn = Button(text=btn_lbl, font_size=sp(15), size_hint_y=None, height=dp(48), background_color=(0,0,0,0), color=(1, 0.65, 0.1, 1), bold=True)
                add_glass(save_lnk_btn, (1, 0.55, 0, 0.18), (1, 0.55, 0, 0.45), radius=12)
                save_lnk_btn.bind(on_release=self.save_link)

                for w in (self.link_name_in, self.link_url_in, save_lnk_btn):
                    box.add_widget(w)

                box.add_widget(Label(text="ТЕКУЩИЕ ССЫЛКИ КЛАНА", color=(1, 0.55, 0, 1), font_size=sp(15), bold=True, size_hint_y=None, height=dp(34)))
                for i, lnk in enumerate(CLAN_LINKS):
                    box.add_widget(self.make_link_row(lnk, i))
            elif self.admin_folder == "players":
                self.cat_spin = Spinner(text="Обычный игрок", values=("Обычный игрок", "Заместитель"), font_size=sp(15), size_hint_y=None, height=dp(46), background_normal='', background_color=(1, 1, 1, 0.08))
                add_glass(self.cat_spin, (1, 1, 1, 0.05), (1, 1, 1, 0.18), radius=10)
                self.nick_in = self.make_glass_input("Ник игрока")
                self.id_in = self.make_glass_input("ID игрока")
                self.role_in = self.make_glass_input("Роль (Снайпер, Зам по КВ...)")

                add_btn = Button(text="ДОБАВИТЬ", font_size=sp(15), size_hint_y=None, height=dp(48), background_color=(0,0,0,0), color=(1, 0.65, 0.1, 1), bold=True)
                add_glass(add_btn, (1, 0.55, 0, 0.18), (1, 0.55, 0, 0.45), radius=12)
                add_btn.bind(on_release=self.add_member)

                for w in (self.cat_spin, self.nick_in, self.id_in, self.role_in, add_btn):
                    box.add_widget(w)

                box.add_widget(Label(text="ЗАМЕСТИТЕЛИ", color=(1, 0.55, 0, 1), font_size=sp(15), bold=True, size_hint_y=None, height=dp(34)))
                for i, z in enumerate(DEPUTIES):
                    box.add_widget(self.make_admin_row(f"{z['nick']} ({z['role']})", 'zam', i))

                box.add_widget(Label(text="ИГРОКИ", color=(1, 0.55, 0, 1), font_size=sp(15), bold=True, size_hint_y=None, height=dp(34)))
                for i, p in enumerate(PLAYERS):
                    box.add_widget(self.make_admin_row(f"{p['nick']} ({p['role']})", 'player', i))

            elif self.admin_folder == "bans":
                self.ban_id = self.make_glass_input("ID пользователя")
                self.ban_time = self.make_glass_input("На сколько (например: 7 дней / Навсегда)")
                self.ban_reason = self.make_glass_input("За что (причина бана)")

                ban_btn = Button(text="ЗАБАНИТЬ", font_size=sp(15), size_hint_y=None, height=dp(48), background_color=(0,0,0,0), color=(1, 0.35, 0.35, 1), bold=True)
                add_glass(ban_btn, (0.9, 0.15, 0.15, 0.2), (1, 0.25, 0.25, 0.5), radius=12)
                ban_btn.bind(on_release=self.add_ban)

                for w in (self.ban_id, self.ban_time, self.ban_reason, ban_btn):
                    box.add_widget(w)

                box.add_widget(Label(text="СПИСОК БАНОВ", color=(1, 0.55, 0, 1), font_size=sp(15), bold=True, size_hint_y=None, height=dp(36)))
                if not BANS:
                    box.add_widget(Label(text="Список банов пуст", color=(0.6, 0.6, 0.6, 1), font_size=sp(14), size_hint_y=None, height=dp(30)))
                for i, b in enumerate(BANS):
                    box.add_widget(self.make_ban_row(b, i))

            elif self.admin_folder == "app":
                status = f"Логотип: {os.path.basename(self.logo_path)}" if self.logo_path else "Логотип не выбран (стоит текст TM_FST)"
                box.add_widget(Label(text=status, color=(0.75, 0.75, 0.75, 1), font_size=sp(14), size_hint_y=None, height=dp(30)))

                pick_btn = Button(text="ВЫБРАТЬ ФОТО ЛОГОТИПА", font_size=sp(15), size_hint_y=None, height=dp(48), background_color=(0,0,0,0), color=(1, 0.65, 0.1, 1), bold=True)
                add_glass(pick_btn, (1, 0.55, 0, 0.18), (1, 0.55, 0, 0.45), radius=12)
                pick_btn.bind(on_release=self.pick_logo)
                box.add_widget(pick_btn)

                test_btn = Button(text="ПРОВЕРИТЬ АНИМАЦИЮ ЗАПУСКА", font_size=sp(14), size_hint_y=None, height=dp(46), background_color=(0,0,0,0), bold=True)
                add_glass(test_btn, (1, 1, 1, 0.06), (1, 1, 1, 0.2), radius=12)
                test_btn.bind(on_release=lambda x: self.show_splash())
                box.add_widget(test_btn)

                box.add_widget(Label(text="ПРАВИЛА КЛАНА", color=(1, 0.55, 0, 1), font_size=sp(15), bold=True, size_hint_y=None, height=dp(34)))
                self.rules_in = self.make_glass_input("Правила клана", text=CLAN_INFO["rules"], multiline=True, h=110)

                save_info_btn = Button(text="СОХРАНИТЬ ПРАВИЛА", font_size=sp(15), size_hint_y=None, height=dp(48), background_color=(0,0,0,0), color=(0.3, 0.95, 0.55, 1), bold=True)
                add_glass(save_info_btn, (0.18, 0.75, 0.35, 0.2), (0.25, 0.9, 0.45, 0.5), radius=12)
                save_info_btn.bind(on_release=self.save_clan_info)

                for w in (self.rules_in, save_info_btn):
                    box.add_widget(w)

        scroll.add_widget(box)
        if animate:
            self.animate_page(scroll, slide_from=0.06)
        else:
            self.root.add_widget(scroll)
    def make_history_row(self, req, idx):
        row = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(108) if req['status'] == 'pending' else dp(74), padding=[dp(14), dp(10)], spacing=dp(8))
        add_glass(row, (1, 0.55, 0, 0.08) if req['status'] == 'pending' else (1, 1, 1, 0.05), (1, 0.55, 0, 0.35) if req['status'] == 'pending' else (1, 1, 1, 0.15), radius=12)
        info_text = f"Пользователь [b]{req['login']}[/b] (ID: {req['user_id']}) пытается войти"
        if req['status'] != 'pending':
            info_text += f"\n[size={int(sp(12))}][color=#ffaa33]Код: {req['code']} ({req['status']})[/color][/size]"
        lbl = Label(text=info_text, markup=True, font_size=sp(14), halign='left', valign='middle')
        lbl.bind(size=lambda w, v: setattr(w, 'text_size', v))
        row.add_widget(lbl)
        if req['status'] == 'pending':
            btn = Button(text="Подтвердить вход", font_size=sp(14), size_hint_y=None, height=dp(40), background_color=(0,0,0,0), color=(0.3, 0.95, 0.55, 1), bold=True)
            add_glass(btn, (0.18, 0.75, 0.35, 0.2), (0.25, 0.9, 0.45, 0.5), radius=10)
            btn.bind(on_release=lambda x: self.approve_login_req(idx))
            row.add_widget(btn)
        return row

    def make_log_row(self, item):
        row = BoxLayout(size_hint_y=None, height=dp(58), padding=[dp(12), dp(6)])
        add_glass(row, (1, 1, 1, 0.05), (1, 1, 1, 0.15), radius=12)
        lbl = Label(text=f"[b][color=#ffaa33]{item['actor']}[/color][/b] • [size={int(sp(11))}][color=#999999]{item['time']}[/color][/size]\n{item['text']}", markup=True, font_size=sp(13), halign='left', valign='middle')
        lbl.bind(size=lambda w, v: setattr(w, 'text_size', v))
        row.add_widget(lbl)
        return row

    def make_account_row(self, login_key, info):
        row = BoxLayout(size_hint_y=None, height=dp(62), padding=[dp(12), dp(6)], spacing=dp(8))
        add_glass(row, (1, 1, 1, 0.05), (1, 1, 1, 0.16), radius=12)
        lbl = Label(text=f"[b]{login_key}[/b] ({info['role']})\n[size={int(sp(11))}][color=#aaaaaa]Пароль: {info['password']} • ID: {info['id']}[/color][/size]", markup=True, font_size=sp(13), halign='left', valign='middle')
        lbl.bind(size=lambda w, v: setattr(w, 'text_size', v))
        row.add_widget(lbl)
        if login_key != "Hukuma":
            del_btn = Button(text="Удалить", font_size=sp(12), size_hint_x=None, width=dp(76), background_color=(0,0,0,0), color=(1, 0.35, 0.35, 1), bold=True)
            add_glass(del_btn, (0.9, 0.15, 0.15, 0.18), (1, 0.25, 0.25, 0.45), radius=8)
            del_btn.bind(on_release=lambda x, k=login_key: self.del_account(k))
            row.add_widget(del_btn)
        return row

    def make_link_row(self, lnk, idx):
        row = BoxLayout(size_hint_y=None, height=dp(64), padding=[dp(12), dp(6)], spacing=dp(6))
        add_glass(row, (1, 1, 1, 0.05), (1, 1, 1, 0.16), radius=12)
        lbl = Label(text=f"[b]{lnk['name']}[/b]\n[size={int(sp(11))}][color=#aaaaaa]{lnk['url']}[/color][/size]", markup=True, font_size=sp(14), halign='left', valign='middle')
        lbl.bind(size=lambda w, v: setattr(w, 'text_size', v))
        row.add_widget(lbl)

        ed_btn = Button(text="Изм.", font_size=sp(12), size_hint_x=None, width=dp(58), background_color=(0,0,0,0), color=(1, 0.65, 0.1, 1), bold=True)
        add_glass(ed_btn, (1, 0.55, 0, 0.18), (1, 0.55, 0, 0.45), radius=8)
        ed_btn.bind(on_release=lambda x: self.start_edit_link(idx))

        del_btn = Button(text="Удал.", font_size=sp(12), size_hint_x=None, width=dp(62), background_color=(0,0,0,0), color=(1, 0.35, 0.35, 1), bold=True)
        add_glass(del_btn, (0.9, 0.15, 0.15, 0.18), (1, 0.25, 0.25, 0.45), radius=8)
        del_btn.bind(on_release=lambda x: self.del_link(idx))

        row.add_widget(ed_btn)
        row.add_widget(del_btn)
        return row

    def make_admin_row(self, text, cat, idx):
        row = BoxLayout(size_hint_y=None, height=dp(50), padding=[dp(12), dp(5)])
        add_glass(row, (1, 1, 1, 0.05), (1, 1, 1, 0.16), radius=12)
        r_lbl = Label(text=text, font_size=sp(14), halign='left', valign='middle')
        r_lbl.bind(size=lambda w, v: setattr(w, 'text_size', v))
        row.add_widget(r_lbl)
        del_btn = Button(text="Удалить", font_size=sp(13), size_hint_x=None, width=dp(82), background_color=(0,0,0,0), color=(1, 0.35, 0.35, 1), bold=True)
        add_glass(del_btn, (0.9, 0.15, 0.15, 0.18), (1, 0.25, 0.25, 0.45), radius=8)
        del_btn.bind(on_release=lambda x: self.del_member(cat, idx))
        row.add_widget(del_btn)
        return row

    def make_ban_row(self, b, idx):
        row = BoxLayout(size_hint_y=None, height=dp(66), padding=[dp(12), dp(6)], spacing=dp(8))
        add_glass(row, (1, 0.2, 0.2, 0.07), (1, 0.25, 0.25, 0.3), radius=12)
        b_lbl = Label(text=f"[b]ID: {b['id']}[/b] ({b['time']})\n[size={int(sp(12))}][color=#cccccc]Причина: {b['reason']}[/color][/size]", markup=True, font_size=sp(14), halign='left', valign='middle')
        b_lbl.bind(size=lambda w, v: setattr(w, 'text_size', v))
        row.add_widget(b_lbl)
        unban_btn = Button(text="Разбан", font_size=sp(13), size_hint_x=None, width=dp(82), background_color=(0,0,0,0), color=(0.3, 0.9, 0.5, 1), bold=True)
        add_glass(unban_btn, (0.18, 0.72, 0.35, 0.18), (0.25, 0.85, 0.45, 0.45), radius=8)
        unban_btn.bind(on_release=lambda x: self.unban_member(idx))
        row.add_widget(unban_btn)
        return row

    def add_account(self, instance):
        l, p, uid = self.acc_login_in.text.strip(), self.acc_pass_in.text.strip(), self.acc_id_in.text.strip()
        if l and p and uid:
            USERS[l] = {"password": p, "role": self.acc_role_spin.text, "id": uid}
            self.add_log(f"Создал аккаунт {l} ({self.acc_role_spin.text})")
            self.show_panel(animate=False)

    def del_account(self, key):
        if key in USERS and key != "Hukuma":
            USERS.pop(key)
            self.add_log(f"Удалил аккаунт {key}")
            self.show_panel(animate=False)

    def save_link(self, instance):
        name, url = self.link_name_in.text.strip(), self.link_url_in.text.strip()
        if name and url:
            if not url.startswith("http"):
                url = "https://" + url
            if self.edit_link_idx is not None:
                CLAN_LINKS[self.edit_link_idx] = {"name": name, "url": url}
                self.add_log(f"Изменил ссылку: {name}")
                self.edit_link_idx = None
            else:
                CLAN_LINKS.append({"name": name, "url": url})
                self.add_log(f"Добавил ссылку: {name}")
            self.show_panel(animate=False)

    def start_edit_link(self, idx):
        self.edit_link_idx = idx
        self.show_panel(animate=False)

    def del_link(self, idx):
        if 0 <= idx < len(CLAN_LINKS):
            removed = CLAN_LINKS.pop(idx)
            self.edit_link_idx = None
            self.add_log(f"Удалил ссылку: {removed['name']}")
        self.show_panel(animate=False)

    def save_clan_info(self, instance):
        if self.rules_in.text.strip():
            CLAN_INFO["rules"] = self.rules_in.text.strip()
            self.add_log("Обновил правила клана")
        self.show_panel(animate=False)

    def add_member(self, instance):
        if self.nick_in.text and self.id_in.text and self.role_in.text:
            nick = self.nick_in.text.strip()
            item = {"nick": nick, "id": f"ID: {self.id_in.text.strip()}", "role": self.role_in.text.strip()}
            (DEPUTIES if self.cat_spin.text == "Заместитель" else PLAYERS).append(item)
            self.add_log(f"Добавил игрока {nick} ({self.cat_spin.text})")
            self.show_panel(animate=False)

    def del_member(self, cat, idx):
        target = DEPUTIES if cat == 'zam' else PLAYERS
        if 0 <= idx < len(target):
            removed = target.pop(idx)
            self.add_log(f"Удалил игрока {removed['nick']}")
        self.show_panel(animate=False)

    def add_ban(self, instance):
        if self.ban_id.text and self.ban_time.text and self.ban_reason.text:
            bid = self.ban_id.text.strip()
            BANS.append({"id": bid, "time": self.ban_time.text.strip(), "reason": self.ban_reason.text.strip()})
            self.add_log(f"Забанил ID {bid} ({self.ban_time.text.strip()})")
            self.show_panel(animate=False)

    def unban_member(self, idx):
        if 0 <= idx < len(BANS):
            removed = BANS.pop(idx)
            self.add_log(f"Разбанил ID {removed['id']}")
        self.show_panel(animate=False)

if __name__ == '__main__':
    ClanApp().run()
