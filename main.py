# Daftar - دفتر حسابات الدكان
import json, os
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.popup import Popup

DATA_FILE = "daftar_data.json"
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, encoding="utf-8") as f:
                return json.load(f)
        except: pass
    return {"customers": [], "sales": [], "expenses": []}
def save_data(d):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

class HomeScreen(Screen):
    def on_enter(self):
        self.clear_widgets()
        d = load_data()
        total_debt = sum(c.get("debt",0) for c in d["customers"])
        today_sales = sum(s["amount"] for s in d["sales"])
        today_exp = sum(e["amount"] for e in d["expenses"])
        lay = BoxLayout(orientation="vertical", padding=15, spacing=10)
        lay.add_widget(Label(text="دفتر حسابات الدكان", font_size=28, bold=True, size_hint_y=None, height=50))
        lay.add_widget(Label(text=f"اجمالي الديون: {total_debt} شيكل", font_size=20))
        lay.add_widget(Label(text=f"مبيعات اليوم: {today_sales} شيكل", font_size=20))
        lay.add_widget(Label(text=f"مصاريف اليوم: {today_exp} شيكل", font_size=20))
        lay.add_widget(Label(text=f"عدد الزباين: {len(d['customers'])}", font_size=18))
        btns = GridLayout(cols=2, spacing=10, size_hint_y=None, height=200)
        for txt, scr in [("الزباين والديون","customers"),("مبيعات","sales"),("مصاريف","expenses"),("زبون جديد","add_customer")]:
            b = Button(text=txt, font_size=20, background_color=(0.1,0.5,0.3,1))
            b.bind(on_press=lambda x, s=scr: setattr(self.manager, "current", s))
            btns.add_widget(b)
        lay.add_widget(btns)
        self.add_widget(lay)

class CustomersScreen(Screen):
    def on_enter(self):
        self.clear_widgets()
        d = load_data()
        lay = BoxLayout(orientation="vertical", padding=10, spacing=8)
        lay.add_widget(Label(text="الزباين والديون", font_size=24, bold=True, size_hint_y=None, height=40))
        scroll = ScrollView()
        inner = BoxLayout(orientation="vertical", size_hint_y=None, spacing=8)
        inner.bind(minimum_height=inner.setter("height"))
        if not d["customers"]:
            inner.add_widget(Label(text="ما في زباين بعد", font_size=18))
        for i,c in enumerate(d["customers"]):
            row = BoxLayout(orientation="horizontal", size_hint_y=None, height=60, spacing=5)
            row.add_widget(Label(text=f"{c['name']} - عليه: {c.get('debt',0)}", font_size=18))
            b1 = Button(text="دين جديد", size_hint_x=None, width=90)
            b1.bind(on_press=lambda x, idx=i: self.add_debt(idx))
            b2 = Button(text="دفع", size_hint_x=None, width=70)
            b2.bind(on_press=lambda x, idx=i: self.add_pay(idx))
            row.add_widget(b1); row.add_widget(b2)
            inner.add_widget(row)
        scroll.add_widget(inner)
        lay.add_widget(scroll)
        back = Button(text="رجوع للرئيسية", size_hint_y=None, height=50)
        back.bind(on_press=lambda x: setattr(self.manager,"current","home"))
        lay.add_widget(back)
        add = Button(text="+ زبون جديد", size_hint_y=None, height=50, background_color=(0,0.6,0,1))
        add.bind(on_press=lambda x: setattr(self.manager,"current","add_customer"))
        lay.add_widget(add)
        self.add_widget(lay)
    def add_debt(self, idx):
        self.show_popup(idx, "دين", 1)
    def add_pay(self, idx):
        self.show_popup(idx, "دفع", -1)
    def show_popup(self, idx, kind, sign):
        d = load_data()
        c = d["customers"][idx]
        box = BoxLayout(orientation="vertical", spacing=10, padding=10)
        inp_amt = TextInput(hint_text="المبلغ", input_filter="float", multiline=False, font_size=20)
        inp_desc = TextInput(hint_text="شو اخد؟ رز، زيت...", multiline=False, font_size=18)
        box.add_widget(Label(text=f"{c['name']} - {kind}", font_size=20))
        box.add_widget(inp_amt); box.add_widget(inp_desc)
        def save(*a):
            try: amt = float(inp_amt.text or 0)
            except: amt = 0
            if amt>0:
                c["debt"] = max(0, c.get("debt",0) + sign*amt)
                save_data(d)
            pop.dismiss(); self.on_enter()
        box.add_widget(Button(text="حفظ", on_press=save, background_color=(0,0.6,0,1)))
        pop = Popup(title=kind, content=box, size_hint=(0.9,0.6))
        pop.open()

class AddCustomerScreen(Screen):
    def on_enter(self):
        self.clear_widgets()
        lay = BoxLayout(orientation="vertical", padding=15, spacing=10)
        lay.add_widget(Label(text="زبون جديد", font_size=24, bold=True))
        self.name_in = TextInput(hint_text="اسم الزبون", multiline=False, font_size=20)
        self.phone_in = TextInput(hint_text="رقم الجوال", multiline=False, font_size=20)
        lay.add_widget(self.name_in); lay.add_widget(self.phone_in)
        def save(*a):
            name = self.name_in.text.strip()
            if name:
                d = load_data()
                d["customers"].append({"name":name,"phone":self.phone_in.text,"debt":0})
                save_data(d)
                self.manager.current="customers"
        lay.add_widget(Button(text="حفظ الزبون", on_press=save, background_color=(0,0.6,0,1), font_size=20))
        lay.add_widget(Button(text="رجوع", on_press=lambda x: setattr(self.manager,"current","home")))
        self.add_widget(lay)

class SimpleAddScreen(Screen):
    kind = "sales"
    title = "مبيعات"
    def on_enter(self):
        self.clear_widgets()
        lay = BoxLayout(orientation="vertical", padding=15, spacing=10)
        lay.add_widget(Label(text=self.title, font_size=24, bold=True))
        self.amt = TextInput(hint_text="المبلغ", input_filter="float", multiline=False, font_size=20)
        self.desc = TextInput(hint_text="الوصف", multiline=False, font_size=20)
        lay.add_widget(self.amt); lay.add_widget(self.desc)
        d = load_data()
        total = sum(x["amount"] for x in d[self.kind])
        lay.add_widget(Label(text=f"المجموع: {total} شيكل", font_size=20))
        def save(*a):
            try: amt=float(self.amt.text or 0)
            except: amt=0
            if amt>0:
                d[self.kind].append({"amount":amt,"desc":self.desc.text})
                save_data(d); self.on_enter()
        lay.add_widget(Button(text="حفظ", on_press=save, background_color=(0,0.6,0,1)))
        lay.add_widget(Button(text="رجوع", on_press=lambda x: setattr(self.manager,"current","home")))
        self.add_widget(lay)

class SalesScreen(SimpleAddScreen):
    kind="sales"; title="مبيعات اليوم"
class ExpensesScreen(SimpleAddScreen):
    kind="expenses"; title="مصاريف الدكان"
class DaftarApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(CustomersScreen(name="customers"))
        sm.add_widget(AddCustomerScreen(name="add_customer"))
        sm.add_widget(SalesScreen(name="sales"))
        sm.add_widget(ExpensesScreen(name="expenses"))
        return sm
if __name__ == "__main__":
    DaftarApp().run()
