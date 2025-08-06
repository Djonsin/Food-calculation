from tkinter import *
from tkinter import simpledialog
from tkinter import messagebox, Toplevel
import json
import os

DATA_FILE = "nutrition_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"products": {}, "templates": {}}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

class NutritionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Калькулятор БЖУ и Калорий")

        self.data = load_data()
        self.products = self.data["products"]
        self.templates = self.data["templates"]
        self.selected_meal = []

        self.create_main_interface()

    def create_main_interface(self):
        # Продукты: добавление нового
        Label(self.root, text="Добавить продукт").grid(row=0, column=0, columnspan=2)

        Label(self.root, text="Название").grid(row=1, column=0)
        self.name_entry = Entry(self.root)
        self.name_entry.grid(row=1, column=1)

        Label(self.root, text="Калории").grid(row=2, column=0)
        self.calories_entry = Entry(self.root)
        self.calories_entry.grid(row=2, column=1)

        Label(self.root, text="Белки").grid(row=3, column=0)
        self.protein_entry = Entry(self.root)
        self.protein_entry.grid(row=3, column=1)

        Label(self.root, text="Жиры").grid(row=4, column=0)
        self.fat_entry = Entry(self.root)
        self.fat_entry.grid(row=4, column=1)

        Label(self.root, text="Углеводы").grid(row=5, column=0)
        self.carbs_entry = Entry(self.root)
        self.carbs_entry.grid(row=5, column=1)

        Button(self.root, text="Сохранить продукт", command=self.save_product).grid(row=6, column=0, columnspan=2, pady=5)

        # Выбор продукта для расчёта
        Label(self.root, text="Выбрать продукт").grid(row=7, column=0, columnspan=2)
        self.selected_product = StringVar(self.root)
        self.update_product_menu()

        Label(self.root, text="Вес (гр)").grid(row=8, column=0)
        self.weight_entry = Entry(self.root)
        self.weight_entry.grid(row=8, column=1)

        Button(self.root, text="Добавить в расчёт", command=self.add_to_meal).grid(row=9, column=0, columnspan=2)

        # Список добавленных продуктов и итог
        self.meal_listbox = Listbox(self.root, width=60, height=15)
        self.meal_listbox.grid(row=0, column=2, rowspan=10, padx=10)

        self.total_label = Label(self.root, text="Итого: 0 ккал, Б:0 г, Ж:0 г, У:0 г", justify=LEFT)
        self.total_label.grid(row=10, column=2, sticky="w", padx=10, pady=5)

        # Шаблоны
        Label(self.root, text="Шаблоны").grid(row=11, column=0, columnspan=2)
        self.template_listbox = Listbox(self.root, height=6)
        self.template_listbox.grid(row=12, column=0, columnspan=2, sticky="we", padx=5)
        self.template_listbox.bind("<<ListboxSelect>>", self.on_template_select)
        self.update_template_listbox()

        # Кнопки управления шаблонами
        Button(self.root, text="Сохранить как шаблон", command=self.save_template).grid(row=11, column=2, pady=5)
        Button(self.root, text="Удалить шаблон", command=self.delete_template).grid(row=12, column=2)

    def update_product_menu(self):
        if hasattr(self, 'product_menu'):
            self.product_menu.destroy()
        product_list = list(self.products.keys()) or ["Нет продуктов"]
        self.selected_product.set(product_list[0])
        self.product_menu = OptionMenu(self.root, self.selected_product, *product_list)
        self.product_menu.grid(row=7, column=1)

    def new_template(self):
        if self.selected_meal:
            if not messagebox.askyesno("Подтвердить", "Очистить текущий список продуктов? Несохранённые данные будут потеряны."):
                return
        self.selected_meal.clear()
        self.update_meal_listbox()

# В create_main_interface добавляем кнопку
        Button(self.root, text="Создать новый шаблон (очистить)", command=self.new_template).grid(row=13, column=2, pady=5)


    def save_product(self):
        name = self.name_entry.get().strip()
        try:
            cal = float(self.calories_entry.get())
            p = float(self.protein_entry.get())
            f = float(self.fat_entry.get())
            c = float(self.carbs_entry.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректные значения БЖУ и калорий.")
            return

        if name:
            self.products[name] = {"calories": cal, "protein": p, "fat": f, "carbs": c}
            self.save_all()
            self.update_product_menu()
            self.name_entry.delete(0, END)
            self.calories_entry.delete(0, END)
            self.protein_entry.delete(0, END)
            self.fat_entry.delete(0, END)
            self.carbs_entry.delete(0, END)
        else:
            messagebox.showerror("Ошибка", "Введите название продукта.")

    def add_to_meal(self):
        product = self.selected_product.get()
        try:
            weight = float(self.weight_entry.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректный вес.")
            return

        if product not in self.products:
            messagebox.showerror("Ошибка", "Продукт не найден.")
            return

        base = self.products[product]
        factor = weight / 100.0
        calculated = {
            "name": product,
            "weight": weight,
            "calories": round(base["calories"] * factor, 1),
            "protein": round(base["protein"] * factor, 1),
            "fat": round(base["fat"] * factor, 1),
            "carbs": round(base["carbs"] * factor, 1)
        }

        self.selected_meal.append(calculated)
        self.update_meal_listbox()

    def update_meal_listbox(self):
        self.meal_listbox.delete(0, END)
        total_cal = total_p = total_f = total_c = 0
        for item in self.selected_meal:
            line = f"{item['name']} ({item['weight']}г): {item['calories']} ккал, Б: {item['protein']} г, Ж: {item['fat']} г, У: {item['carbs']} г"
            self.meal_listbox.insert(END, line)
            total_cal += item["calories"]
            total_p += item["protein"]
            total_f += item["fat"]
            total_c += item["carbs"]

        self.total_label.config(text=f"Итого: {round(total_cal,1)} ккал, Б: {round(total_p,1)} г, Ж: {round(total_f,1)} г, У: {round(total_c,1)} г")

    def save_template(self):
        if not self.selected_meal:
            messagebox.showinfo("Пусто", "Сначала добавьте продукты.")
            return

        name = simpledialog.askstring("Сохранить шаблон", "Введите имя шаблона:")
        if not name:
            return
        self.templates[name] = self.selected_meal.copy()
        self.save_all()
        self.update_template_listbox()
        messagebox.showinfo("Готово", f"Шаблон '{name}' сохранён.")

    def update_template_listbox(self):
        self.template_listbox.delete(0, END)
        for name in sorted(self.templates.keys()):
            self.template_listbox.insert(END, name)

    def on_template_select(self, event):
        selection = self.template_listbox.curselection()
        if selection:
            name = self.template_listbox.get(selection[0])
            self.selected_meal = self.templates[name].copy()
            self.update_meal_listbox()

    def delete_template(self):
        selection = self.template_listbox.curselection()
        if not selection:
            messagebox.showinfo("Ошибка", "Выберите шаблон для удаления.")
            return
        name = self.template_listbox.get(selection[0])
        if messagebox.askyesno("Удалить шаблон", f"Вы действительно хотите удалить шаблон '{name}'?"):
            del self.templates[name]
            self.save_all()
            self.update_template_listbox()
            self.selected_meal.clear()
            self.update_meal_listbox()

    def save_all(self):
        self.data["products"] = self.products
        self.data["templates"] = self.templates
        save_data(self.data)

if __name__ == "__main__":
    root = Tk()
    app = NutritionApp(root)
    root.mainloop()

