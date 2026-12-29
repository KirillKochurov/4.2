import tkinter as tk
from tkinter import messagebox, simpledialog
import ctypes
import os

# ============================================================
# ОБЁРТКИ ДЛЯ МОДУЛЕЙ
# ============================================================

class DequeCLib:
    """Обёртка для C++ модуля (двусвязный список на динамической памяти)"""

    def __init__(self, lib_path):
        self.lib = ctypes.CDLL(lib_path)
        self.lib.createDeque.restype = ctypes.c_void_p
        self.lib.createDeque.argtypes = []
        self.lib.destroyDeque.argtypes = [ctypes.c_void_p]
        self.lib.pushFront.argtypes = [ctypes.c_void_p, ctypes.c_int]
        self.lib.pushBack.argtypes = [ctypes.c_void_p, ctypes.c_int]
        self.lib.popFront.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]
        self.lib.popFront.restype = ctypes.c_int
        self.lib.popBack.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]
        self.lib.popBack.restype = ctypes.c_int
        self.lib.getSize.argtypes = [ctypes.c_void_p]
        self.lib.getSize.restype = ctypes.c_int
        self.lib.getElement.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(ctypes.c_int)]
        self.lib.getElement.restype = ctypes.c_int
        self.lib.clearDeque.argtypes = [ctypes.c_void_p]
        self.lib.moveExtreme.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
        self.deque = self.lib.createDeque()

    def push_front(self, value):
        self.lib.pushFront(self.deque, value)

    def push_back(self, value):
        self.lib.pushBack(self.deque, value)

    def pop_front(self):
        value = ctypes.c_int()
        ok = self.lib.popFront(self.deque, ctypes.byref(value))
        return value.value if ok else None

    def pop_back(self):
        value = ctypes.c_int()
        ok = self.lib.popBack(self.deque, ctypes.byref(value))
        return value.value if ok else None

    def get_size(self):
        return self.lib.getSize(self.deque)

    def get_element(self, index):
        value = ctypes.c_int()
        ok = self.lib.getElement(self.deque, index, ctypes.byref(value))
        return value.value if ok else None

    def get_all_elements(self):
        return [self.get_element(i) for i in range(self.get_size())
                if self.get_element(i) is not None]

    def clear(self):
        self.lib.clearDeque(self.deque)

    def move_extreme(self, find_max, position):
        self.lib.moveExtreme(self.deque, find_max, position)

    def destroy(self):
        if getattr(self, 'deque', None):
            self.lib.destroyDeque(self.deque)
            self.deque = None


class _Node:
    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None


class DequePython:
    """Python модуль (резервный вариант)"""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def push_front(self, value):
        node = _Node(value)
        node.next = self.head
        if self.head:
            self.head.prev = node
        else:
            self.tail = node
        self.head = node
        self.size += 1

    def push_back(self, value):
        node = _Node(value)
        node.prev = self.tail
        if self.tail:
            self.tail.next = node
        else:
            self.head = node
        self.tail = node
        self.size += 1

    def pop_front(self):
        if self.size == 0:
            return None
        node = self.head
        value = node.value
        self.head = node.next
        if self.head:
            self.head.prev = None
        else:
            self.tail = None
        self.size -= 1
        return value

    def pop_back(self):
        if self.size == 0:
            return None
        node = self.tail
        value = node.value
        self.tail = node.prev
        if self.tail:
            self.tail.next = None
        else:
            self.head = None
        self.size -= 1
        return value

    def get_size(self):
        return self.size

    def get_element(self, index):
        if index < 0 or index >= self.size:
            return None
        cur = self.head
        for _ in range(index):
            cur = cur.next
        return cur.value

    def get_all_elements(self):
        res, cur = [], self.head
        while cur:
            res.append(cur.value)
            cur = cur.next
        return res

    def clear(self):
        self.head = self.tail = None
        self.size = 0

    def move_extreme(self, find_max, position):
        if self.size == 0:
            return
        cur = self.head
        best = cur
        while cur:
            if (find_max and cur.value > best.value) or \
               (not find_max and cur.value < best.value):
                best = cur
            cur = cur.next
        value = best.value
        if best.prev:
            best.prev.next = best.next
        else:
            self.head = best.next
        if best.next:
            best.next.prev = best.prev
        else:
            self.tail = best.prev
        self.size -= 1
        if position == 0:
            self.push_front(value)
        elif position == 2:
            self.push_back(value)
        else:
            self._insert_at_middle(value)

    def _insert_at_middle(self, value):
        if self.size == 0:
            self.push_front(value)
            return
        mid = self.size // 2
        cur = self.head
        for _ in range(mid):
            cur = cur.next
        node = _Node(value)
        node.prev = cur.prev
        node.next = cur
        if cur.prev:
            cur.prev.next = node
        else:
            self.head = node
        cur.prev = node
        self.size += 1

    def destroy(self):
        self.clear()


# ============================================================
# ГЛАВНЫЙ GUI
# ============================================================

class DequeGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Дек - Графический интерфейс")
        self.root.geometry("750x600")

        self.deque_lib = None
        self.current_module = tk.StringVar(value="cpp")
        self.lib_type_name = ""

        self.setup_ui()
        self.switch_module("cpp")
        self.update_display()

    def setup_ui(self):
        # Выбор модуля
        module_frame = tk.Frame(self.root, bg="#e0e0e0", pady=8)
        module_frame.pack(fill=tk.X, padx=10, pady=5)
        tk.Label(module_frame, text="Модуль:", font=('Arial', 10, 'bold'),
                 bg="#e0e0e0").pack(side=tk.LEFT, padx=10)

        self.rb_cpp = tk.Radiobutton(module_frame, text="C++ (структуры)",
                                     variable=self.current_module, value="cpp",
                                     command=lambda: self.switch_module("cpp"),
                                     font=('Arial', 10), bg="#e0e0e0")
        self.rb_cpp.pack(side=tk.LEFT, padx=5)

        self.rb_py = tk.Radiobutton(module_frame, text="Python",
                                    variable=self.current_module, value="python",
                                    command=lambda: self.switch_module("python"),
                                    font=('Arial', 10), bg="#e0e0e0")
        self.rb_py.pack(side=tk.LEFT, padx=5)

        # Кнопки операций
        top_frame = tk.Frame(self.root, pady=10)
        top_frame.pack(fill=tk.X, padx=10)

        btn_frame1 = tk.Frame(top_frame)
        btn_frame1.pack(fill=tk.X, pady=5)
        tk.Button(btn_frame1, text="В начало", command=self.push_front,
                  bg="lightgreen", width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame1, text="В конец", command=self.push_back,
                  bg="lightgreen", width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame1, text="Из начала", command=self.pop_front,
                  bg="lightyellow", width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame1, text="Из конца", command=self.pop_back,
                  bg="lightyellow", width=12).pack(side=tk.LEFT, padx=5)

        btn_frame2 = tk.Frame(top_frame)
        btn_frame2.pack(fill=tk.X, pady=5)
        tk.Button(btn_frame2, text="MAX в...",
                  command=lambda: self.move_extreme_gui(1), width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame2, text="MIN в...",
                  command=lambda: self.move_extreme_gui(0), width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame2, text="Очистить", command=self.clear,
                  bg="lightcoral", width=12).pack(side=tk.LEFT, padx=5)

        # Поле ввода
        input_frame = tk.Frame(top_frame)
        input_frame.pack(fill=tk.X, pady=5)
        tk.Label(input_frame, text="Значение:", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        self.value_entry = tk.Entry(input_frame, width=20, font=('Arial', 11))
        self.value_entry.pack(side=tk.LEFT, padx=5)
        self.value_entry.bind('<Return>', lambda e: self.push_back())

        # ===== ВИЗУАЛИЗАЦИЯ С ПРОКРУТКОЙ =====
        display_frame = tk.Frame(self.root, pady=10)
        display_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        tk.Label(display_frame, text="Содержимое дека:",
                 font=('Arial', 12, 'bold')).pack(anchor=tk.W)

        # Контейнер для canvas + scrollbar
        canvas_container = tk.Frame(display_frame)
        canvas_container.pack(fill=tk.BOTH, expand=True, pady=5)

        # Горизонтальный scrollbar
        self.h_scrollbar = tk.Scrollbar(canvas_container, orient=tk.HORIZONTAL)
        self.h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)

        # Canvas с прокруткой
        self.canvas = tk.Canvas(canvas_container, bg='white', height=250,
                                xscrollcommand=self.h_scrollbar.set)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.h_scrollbar.config(command=self.canvas.xview)

        # Инфо-панель
        info_frame = tk.Frame(self.root, bg="#f0f0f0")
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        self.size_label = tk.Label(info_frame, text="Размер: 0",
                                   font=('Arial', 10), bg="#f0f0f0")
        self.size_label.pack(side=tk.LEFT)
        self.lib_label = tk.Label(info_frame, text="", font=('Arial', 10, 'bold'),
                                  fg="blue", bg="#f0f0f0")
        self.lib_label.pack(side=tk.RIGHT, padx=10)
        self.status_label = tk.Label(info_frame, text="Готов", font=('Arial', 10),
                                     fg='green', bg="#f0f0f0")
        self.status_label.pack(side=tk.RIGHT)

    def switch_module(self, module_name):
        if self.deque_lib:
            try:
                self.deque_lib.destroy()
            except Exception:
                pass

        base_dir = os.path.dirname(os.path.abspath(__file__))

        try:
            if module_name == "cpp":
                lib_path = os.path.join(base_dir, "deque_lib.dll")
                if not os.path.exists(lib_path):
                    raise FileNotFoundError(
                        f"Файл {lib_path} не найден.\n"
                        f"Скомпилируйте: gcc -shared -o deque_lib.dll deque_lib.c")
                self.deque_lib = DequeCLib(lib_path)
                self.lib_type_name = "C++ (структуры)"
                self.rb_cpp.config(fg="green")
                self.rb_py.config(fg="black")
            else:
                self.deque_lib = DequePython()
                self.lib_type_name = "Python"
                self.rb_cpp.config(fg="black")
                self.rb_py.config(fg="green")

            self.lib_label.config(text=f"Модуль: {self.lib_type_name}")
            self.status_label.config(text=f"Переключено на {self.lib_type_name}", fg='blue')
            self.update_display()

        except Exception as e:
            messagebox.showerror("Ошибка загрузки модуля",
                                 f"Не удалось загрузить модуль '{module_name}':\n{e}\n\n"
                                 f"Переключаюсь на Python.")
            self.current_module.set("python")
            self.switch_module("python")

    def update_display(self):
        try:
            elements = self.deque_lib.get_all_elements()
            size = self.deque_lib.get_size()
            self.canvas.delete('all')

            if elements:
                box_width, box_height, spacing = 70, 50, 15
                padding = 20  # отступы по краям
                start_y = 80

                # Рассчитываем общую ширину содержимого
                total_width = len(elements) * (box_width + spacing) - spacing + padding * 2

                # Устанавливаем scrollregion — виртуальная область canvas
                self.canvas.config(scrollregion=(0, 0, total_width, 300))

                start_x = padding

                for i, value in enumerate(elements):
                    x = start_x + i * (box_width + spacing)
                    color = 'lightblue'
                    if i == 0:
                        color = 'lightgreen'
                    elif i == len(elements) - 1:
                        color = 'lightyellow'
                    self.canvas.create_rectangle(x, start_y, x + box_width, start_y + box_height,
                                                 fill=color, outline='black', width=2)
                    self.canvas.create_text(x + box_width // 2, start_y + box_height // 2,
                                            text=str(value), font=('Arial', 11, 'bold'))
                    if i < len(elements) - 1:
                        self.canvas.create_line(x + box_width, start_y + box_height // 2,
                                                x + box_width + spacing, start_y + box_height // 2,
                                                arrow=tk.LAST, fill='gray')

                # Подписи HEAD и TAIL
                self.canvas.create_text(start_x + 35, start_y - 15, text="HEAD",
                                        fill='red', font=('Arial', 9, 'bold'))
                last_x = start_x + (len(elements) - 1) * (box_width + spacing) + 35
                self.canvas.create_text(last_x, start_y - 15, text="TAIL",
                                        fill='red', font=('Arial', 9, 'bold'))

                # Прокручиваем к последнему добавленному элементу (в конец)
                self.canvas.xview_moveto(1.0)
            else:
                self.canvas.config(scrollregion=(0, 0, 750, 300))
                self.canvas.create_text(375, 125, text="Дек пуст",
                                        font=('Arial', 16), fill='gray')

            self.size_label.config(text=f"Размер: {size}")
            if self.status_label.cget('fg') != 'blue':
                self.status_label.config(text="Готов", fg='green')
        except Exception as e:
            self.status_label.config(text=f"Ошибка: {e}", fg='red')

    def push_front(self):
        try:
            value = int(self.value_entry.get())
            self.deque_lib.push_front(value)
            self.value_entry.delete(0, tk.END)
            self.update_display()
        except ValueError:
            messagebox.showerror("Ошибка", "Введите целое число")

    def push_back(self):
        try:
            value = int(self.value_entry.get())
            self.deque_lib.push_back(value)
            self.value_entry.delete(0, tk.END)
            self.update_display()
        except ValueError:
            messagebox.showerror("Ошибка", "Введите целое число")

    def pop_front(self):
        if self.deque_lib.get_size() == 0:
            messagebox.showwarning("Внимание", "Дек пуст!")
            return
        value = self.deque_lib.pop_front()
        self.status_label.config(text=f"Удалено из начала: {value}", fg='blue')
        self.update_display()

    def pop_back(self):
        if self.deque_lib.get_size() == 0:
            messagebox.showwarning("Внимание", "Дек пуст!")
            return
        value = self.deque_lib.pop_back()
        self.status_label.config(text=f"Удалено из конца: {value}", fg='blue')
        self.update_display()

    def move_extreme_gui(self, find_max):
        if self.deque_lib.get_size() == 0:
            messagebox.showwarning("Внимание", "Дек пуст!")
            return
        position = simpledialog.askinteger(
            "Позиция", "Куда переместить?\n0 - начало\n1 - середина\n2 - конец",
            minvalue=0, maxvalue=2)
        if position is not None:
            self.deque_lib.move_extreme(find_max, position)
            name = "MAX" if find_max else "MIN"
            self.status_label.config(text=f"{name} перемещён в позицию {position}", fg='blue')
            self.update_display()

    def clear(self):
        if self.deque_lib.get_size() == 0:
            messagebox.showinfo("Информация", "Дек уже пуст")
            return
        self.deque_lib.clear()
        self.status_label.config(text="Дек очищен", fg='blue')
        self.update_display()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = DequeGUI()
    app.run()