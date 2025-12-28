"""
Automatizador de Macros Profesional Definitivo
- Macros principales y anidados
- Condicionales múltiples
- Bucles, delays, acciones por coordenadas o imágenes
- Guardado/carga de perfiles completos
- Cancelación de ejecución
- GUI completa sin preview
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from dataclasses import dataclass, asdict, field
import pyautogui
import threading
import time
import os
import json
import logging

logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(message)s', datefmt='%H:%M:%S')

@dataclass
class Macro:
    tipo: str  # Imagen, Coordenada, Condicional, MacroAnidado
    titulo: str
    accion: str = "Clic"  # Clic, Doble clic, Esperar
    tiempo: float = 1.0
    num_clicks: int = 1
    delay_clicks: float = 0.1
    x: int = None
    y: int = None
    imagen: str = None
    condicion: list = field(default_factory=list)
    repeticiones: int = 1
    macros_anidados: list = field(default_factory=list)

class MacroApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Automatizador de Macros Profesional Definitivo")
        self.root.geometry("1200x900")
        self.macros = []
        self.profiles_to_run = []
        self.running = False
        self.create_ui()

    # ================== UI ======================
    def create_ui(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_config = ttk.Frame(self.notebook)
        self.tab_lista = ttk.Frame(self.notebook)
        self.tab_profiles = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_config, text="Configurar Macro")
        self.notebook.add(self.tab_lista, text="Lista de Macros")
        self.notebook.add(self.tab_profiles, text="Perfiles")

        self.build_tab_config()
        self.build_tab_lista()
        self.build_tab_profiles()

    def build_tab_config(self):
        f = self.tab_config
        tk.Label(f, text="Tipo de acción:").grid(row=0, column=0, sticky="e")
        self.combo_tipo = ttk.Combobox(f, values=["Imagen", "Coordenada", "Condicional", "MacroAnidado"], width=25)
        self.combo_tipo.current(0)
        self.combo_tipo.grid(row=0, column=1, sticky="w")
        self.combo_tipo.bind("<<ComboboxSelected>>", self.actualizar_tipo)

        tk.Label(f, text="Título de Macro:").grid(row=1, column=0, sticky="e")
        self.entry_titulo = tk.Entry(f, width=30)
        self.entry_titulo.grid(row=1, column=1, sticky="w")

        # Imagen y coordenadas
        tk.Label(f, text="Imagen:").grid(row=2, column=0, sticky="e")
        self.entry_imagen = tk.Entry(f, width=40)
        self.entry_imagen.grid(row=2, column=1, sticky="w")
        tk.Button(f, text="Examinar", command=self.seleccionar_imagen).grid(row=2, column=2, sticky="w")

        tk.Label(f, text="X:").grid(row=3, column=0, sticky="e")
        self.entry_coord_x = tk.Entry(f, width=10)
        self.entry_coord_x.grid(row=3, column=1, sticky="w")
        tk.Label(f, text="Y:").grid(row=3, column=2, sticky="e")
        self.entry_coord_y = tk.Entry(f, width=10)
        self.entry_coord_y.grid(row=3, column=3, sticky="w")
        tk.Button(f, text="Grabar Coordenada", command=self.grabar_coordenada_overlay).grid(row=3, column=4)

        # Acción, clics, delay, tiempo y repeticiones
        tk.Label(f, text="Acción:").grid(row=4, column=0, sticky="e")
        self.combo_accion = ttk.Combobox(f, values=["Clic","Doble clic","Esperar"], width=20)
        self.combo_accion.current(0)
        self.combo_accion.grid(row=4, column=1, sticky="w")

        tk.Label(f, text="Número de clics:").grid(row=4, column=2, sticky="e")
        self.spin_clicks = tk.Spinbox(f, from_=1,to=20,width=5)
        self.spin_clicks.grid(row=4,column=3,sticky="w")
        self.spin_clicks.delete(0,"end"); self.spin_clicks.insert(0,"1")

        tk.Label(f,text="Delay entre clics:").grid(row=5,column=0,sticky="e")
        self.entry_delay = tk.Entry(f,width=5); self.entry_delay.insert(0,"0.1"); self.entry_delay.grid(row=5,column=1,sticky="w")

        tk.Label(f,text="Tiempo de espera (s):").grid(row=5,column=2,sticky="e")
        self.entry_espera = tk.Entry(f,width=5); self.entry_espera.insert(0,"1"); self.entry_espera.grid(row=5,column=3,sticky="w")

        tk.Label(f,text="Repeticiones:").grid(row=6,column=0,sticky="e")
        self.spin_reps = tk.Spinbox(f, from_=1,to=50,width=5); self.spin_reps.grid(row=6,column=1,sticky="w")
        self.spin_reps.delete(0,"end"); self.spin_reps.insert(0,"1")

        tk.Button(f,text="Agregar Macro",command=self.agregar_macro,bg="#4CAF50",fg="white").grid(row=7,column=0,columnspan=5,sticky="ew",pady=10)
        self.actualizar_tipo()

    def build_tab_lista(self):
        f = self.tab_lista
        self.listbox_macros = tk.Listbox(f,width=120,height=25, selectmode="extended")
        self.listbox_macros.pack(side="left",padx=5,pady=5)
        frame_buttons = tk.Frame(f); frame_buttons.pack(side="left",fill="y",padx=5,pady=5)
        tk.Button(frame_buttons,text="Ejecutar",command=self.ejecutar_macros,bg="#2196F3",fg="white").pack(fill="x",pady=2)
        tk.Button(frame_buttons,text="Detener",command=self.detener_macros,bg="#f44336",fg="white").pack(fill="x",pady=2)
        tk.Button(frame_buttons,text="Eliminar",command=self.eliminar_macro,bg="#9E9E9E",fg="white").pack(fill="x",pady=2)
        tk.Button(frame_buttons,text="Limpiar",command=self.limpiar_macros,bg="#FF9800",fg="white").pack(fill="x",pady=2)

    def build_tab_profiles(self):
        f = self.tab_profiles
        tk.Button(f,text="Guardar Perfil",command=self.guardar_perfil,bg="#4CAF50",fg="white").grid(row=0,column=0,padx=5,pady=5)
        tk.Button(f,text="Cargar Perfil",command=self.cargar_perfil,bg="#2196F3",fg="white").grid(row=0,column=1,padx=5,pady=5)
        tk.Button(f,text="Encadenar Perfil",command=self.encadenar_perfil,bg="#FF9800",fg="white").grid(row=0,column=2,padx=5,pady=5)
        tk.Button(f,text="Ejecutar Perfiles Encadenados",command=self.ejecutar_perfiles_encadenados,bg="#9C27B0",fg="white").grid(row=0,column=3,padx=5,pady=5)

    # ================== Funciones ======================
    def actualizar_tipo(self,event=None):
        tipo = self.combo_tipo.get()
        self.entry_imagen.config(state="normal" if tipo=="Imagen" else "disabled")
        self.entry_coord_x.config(state="normal" if tipo in ["Coordenada","Condicional"] else "disabled")
        self.entry_coord_y.config(state="normal" if tipo in ["Coordenada","Condicional"] else "disabled")

    def seleccionar_imagen(self):
        f = filedialog.askopenfilename(filetypes=[("PNG","*.png"),("JPEG","*.jpg;*.jpeg")])
        if f: self.entry_imagen.delete(0,"end"); self.entry_imagen.insert(0,f)

    def grabar_coordenada_overlay(self):
        overlay = tk.Toplevel(self.root)
        overlay.attributes("-fullscreen",True)
        overlay.attributes("-alpha",0.3)
        overlay.attributes("-topmost",True)
        overlay.config(bg="black")
        tk.Label(overlay,text="Haz clic para grabar coordenada (ESC cancelar)",bg="yellow",font=("Arial",20)).pack(pady=50)
        overlay.bind("<Button-1>",lambda e:self._capturar_coord(e,overlay))
        overlay.bind("<Escape>",lambda e: overlay.destroy())
    def _capturar_coord(self,e,overlay):
        self.entry_coord_x.delete(0,"end"); self.entry_coord_x.insert(0,str(e.x_root))
        self.entry_coord_y.delete(0,"end"); self.entry_coord_y.insert(0,str(e.y_root))
        overlay.destroy(); messagebox.showinfo("Coordenada grabada",f"({e.x_root},{e.y_root})")

    def agregar_macro(self):
        try:
            tipo=self.combo_tipo.get();titulo=self.entry_titulo.get().strip()
            accion=self.combo_accion.get();tiempo=float(self.entry_espera.get())
            num_clicks=int(self.spin_clicks.get());delay=float(self.entry_delay.get())
            reps=int(self.spin_reps.get())
        except: messagebox.showerror("Error","Valores numéricos inválidos"); return

        macro = Macro(tipo=tipo,titulo=titulo,accion=accion,tiempo=tiempo,num_clicks=num_clicks,delay_clicks=delay,repeticiones=reps)
        if tipo=="Imagen": macro.imagen=self.entry_imagen.get()
        elif tipo in ["Coordenada","Condicional"]:
            try: macro.x=int(self.entry_coord_x.get()); macro.y=int(self.entry_coord_y.get())
            except: messagebox.showerror("Error","Coordenadas inválidas"); return
        elif tipo=="MacroAnidado":
            selected = self.listbox_macros.curselection()
            if not selected: messagebox.showerror("Error","Seleccione al menos un macro para anidar"); return
            macro.macros_anidados = [self.macros[i] for i in selected]

        self.macros.append(macro)
        self.listbox_macros.insert(tk.END,titulo)
        self.limpiar_inputs()

    def limpiar_inputs(self):
        self.entry_titulo.delete(0,"end"); self.entry_imagen.delete(0,"end")
        self.entry_coord_x.delete(0,"end"); self.entry_coord_y.delete(0,"end")

    def eliminar_macro(self):
        sel=self.listbox_macros.curselection()
        if sel: idx=sel[0]; self.listbox_macros.delete(idx); self.macros.pop(idx)

    def limpiar_macros(self): self.listbox_macros.delete(0,"end"); self.macros.clear()

    # ================== Ejecución ======================
    def ejecutar_macros(self):
        if not self.macros: messagebox.showwarning("Aviso","No hay macros")
        elif self.running: messagebox.showwarning("Aviso","Macros ya corriendo")
        else: self.running=True; threading.Thread(target=self._run_macros,args=(self.macros,)).start()

    def detener_macros(self): self.running=False; messagebox.showinfo("Detenido","Ejecución detenida")

    def _run_macros(self,macros):
        for m in macros:
            if not self.running: break
            for r in range(m.repeticiones):
                if not self.running: break
                try:
                    if m.tipo=="Condicional" and m.condicion:
                        skip=False
                        for cond in m.condicion:
                            existe=pyautogui.locateOnScreen(cond["imagen"],confidence=0.8)!=None
                            if existe!=cond.get("existe",True): skip=True; break
                        if skip: continue

                    if m.tipo=="MacroAnidado" and m.macros_anidados:
                        self._run_macros(m.macros_anidados)
                        continue

                    if m.accion=="Esperar": time.sleep(m.tiempo); continue
                    if m.tipo=="Imagen": loc=pyautogui.locateOnScreen(m.imagen,confidence=0.8)
                    if m.tipo=="Imagen" and loc: x,y=pyautogui.center(loc)
                    elif m.tipo=="Imagen": continue
                    else: x,y=m.x,m.y
                    for _ in range(m.num_clicks):
                        pyautogui.click(x,y); time.sleep(m.delay_clicks)
                    time.sleep(m.tiempo)
                except Exception as e: logging.error(f"Macro {m.titulo}: {e}")
        self.running=False

    # ================== Perfiles ======================
    def guardar_perfil(self):
        if not self.macros: messagebox.showerror("Error","No hay macros"); return
        fn=filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("JSON","*.json")])
        if fn:
            def serialize_macro(m):
                d=asdict(m)
                d["macros_anidados"]=[serialize_macro(ma) for ma in m.macros_anidados] if m.macros_anidados else []
                return d
            data={"nombre":os.path.basename(fn),"macros":[serialize_macro(m) for m in self.macros]}
            with open(fn,"w") as f: json.dump(data,f,indent=4)
            messagebox.showinfo("Guardado",f"Perfil guardado en {fn}")

    def cargar_perfil(self):
        fn=filedialog.askopenfilename(filetypes=[("JSON","*.json")])
        if fn:
            with open(fn,"r") as f: data=json.load(f)
            def deserialize_macro(d):
                m = Macro(**{k:v for k,v in d.items() if k!="macros_anidados"})
                m.macros_anidados=[deserialize_macro(ma) for ma in d.get("macros_anidados",[])]
                return m
            for md in data.get("macros",[]): m=deserialize_macro(md); self.macros.append(m); self.listbox_macros.insert(tk.END,m.titulo)
            messagebox.showinfo("Cargado",f"Perfil {data.get('nombre','')} cargado")

    def encadenar_perfil(self):
        fn=filedialog.askopenfilename(filetypes=[("JSON","*.json")])
        if fn: self.profiles_to_run.append(fn); messagebox.showinfo("Encadenado",f"Perfil {os.path.basename(fn)} añadido")

    def ejecutar_perfiles_encadenados(self):
        if not self.profiles_to_run: messagebox.showerror("Error","No hay perfiles")
        elif self.running: messagebox.showwarning("Aviso","Macros ya corriendo")
        else: self.running=True; threading.Thread(target=self._run_profiles).start()

    def _run_profiles(self):
        for perfil in self.profiles_to_run:
            if not self.running: break
            with open(perfil,"r") as f: data=json.load(f)
            def deserialize_macro(d):
                m = Macro(**{k:v for k,v in d.items() if k!="macros_anidados"})
                m.macros_anidados=[deserialize_macro(ma) for ma in d.get("macros_anidados",[])]
                return m
            macros=[deserialize_macro(m) for m in data.get("macros",[])]
            self._run_macros(macros)
        self.running=False

if __name__=="__main__":
    root=tk.Tk(); app=MacroApp(root); root.mainloop()
