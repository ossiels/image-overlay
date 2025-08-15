import tkinter as tk
from PIL import Image, ImageTk, ImageGrab
from tkinter import filedialog
import ctypes
import keyboard
import io

GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020

resize_changer_sensitivity = 10 / 100
file_path = None

dimensions = { 'width': 300, 'height': 300 }
alpha_changer_sensitivity = 0.07

def on_image_close():
    global file_path
    file_path = None
    
    image_window.withdraw()
    main_app.wm_deiconify()

def go_to_image_window():
    image_window.load_img(file_path)
    main_app.withdraw()
    image_window.deiconify()

def change_alpha(event):
    current_alpha = image_window.attributes("-alpha")
    increment = alpha_changer_sensitivity
    if event.delta < 0:
        increment = -increment
    new_alpha = current_alpha + increment
    new_alpha = max(0.1, new_alpha)
    new_alpha = min(1.0, new_alpha)
    image_window.attributes("-alpha", new_alpha)

class MainApp(tk.Tk):
    def __init__(self, onImageSelected):
        super().__init__()
        self.title("Seleccion de imagen")
        self.geometry(f"{dimensions['width']}x{dimensions['height']}")
        self.resizable(False, False)
        self.onImageSelected = onImageSelected

        label = tk.Label(self, text="Selecciona una imagen")
        label.pack(pady=10)

        button = tk.Button(self, text="Seleccionar imagen", command=self.showFileSelection)
        button.pack(pady=10)

    def showFileSelection(self):
        response = filedialog.askopenfilename(title="Select an image", filetypes=[("Image files", "*.jpg;*.jpeg;*.png")])
        if not response:
            return
        global file_path
        file_path = response
        self.onImageSelected()

class ImageWindow(tk.Toplevel):
    def __init__(self):
        super().__init__()
        self.overrideredirect(True)
        self.attributes("-alpha", 0.7)
        self.attributes("-topmost", True)
        self.label = tk.Label(self, image=None)
        self.label.pack()
        self.original_img = None
        self.displayed_img = None
        self.zoom = 100 / 100
        self._offset_x = 0
        self._offset_y = 0
        self.bind('<Button-1>', self.initial_click)
        self.bind('<B1-Motion>', self.move)

        self.menu = tk.Menu(self, tearoff=0)
        # self.menu.add_command(label="Opción 1", command=lambda: print("Elegiste Opción 1"))
        # self.menu.add_command(label="Opción 2", command=lambda: print("Elegiste Opción 2"))
        # self.menu.add_separator()
        self.menu.add_command(label="Salir", command=on_image_close)
        
        self.bind("<Button-3>", self.show_menu)
        self.bind("<Control-MouseWheel>", self.resize_image)
        self.bind("<MouseWheel>", change_alpha)

    def initial_click(self, event):
        self.offset_x = event.x
        self.offset_y = event.y

    def move(self, event):
        x = image_window.winfo_pointerx() - self.offset_x
        y = image_window.winfo_pointery() - self.offset_y
        image_window.geometry(f"+{x}+{y}")

    def resize_image(self, event):
        img = self.original_img.copy()
        increment = resize_changer_sensitivity
        if event.delta < 0:
            increment = -increment

        self.zoom += increment
        new_width = int(self.original_img.width * self.zoom)
        new_height = int(self.original_img.height * self.zoom)
        
        img = img.resize(size=(new_width, new_height))
        self.set_displayed_img(img)

    def show_menu(self, event):
        self.menu.post(event.x_root, event.y_root)


    def load_img(self, image_path):
        print(f"Cargando imagen: {image_path}")
        img = Image.open(image_path)
        self.original_img = img
        self.set_displayed_img(img)
    
    def set_displayed_img(self, img):
        self.displayed_img = ImageTk.PhotoImage(img)
        self.label.config(image=self.displayed_img)
        self.label.pack()

def toggle_clickability():
        hwnd = get_hwnd(image_window)
        current_style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        if current_style & WS_EX_TRANSPARENT:
            print("Desactivando click-through")
            nuevo_estilo = current_style & ~WS_EX_TRANSPARENT
        else:
            print("Activando click-through")
            nuevo_estilo = current_style | WS_EX_TRANSPARENT
        ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, nuevo_estilo)

def get_hwnd(window):
    return ctypes.windll.user32.GetParent(window.winfo_id())
        






main_app = MainApp(go_to_image_window)

image_window = ImageWindow()
image_window.withdraw()

keyboard.add_hotkey('ctrl + .', toggle_clickability)
keyboard.add_hotkey('left shift + right shift', on_image_close)
image_window.protocol("WM_DELETE_WINDOW", on_image_close)

main_app.mainloop()
