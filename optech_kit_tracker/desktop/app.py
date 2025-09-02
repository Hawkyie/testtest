import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import tkinter.font as tkfont

from storage.json_store import init_store, load_data, save_data, import_device_json
from models.device import create_device_from_api
import utils




init_store()
devices = load_data()
today = utils.today_iso_date()

def add_btn_clicked():
    name = simpledialog.askstring("Add a Device", "Please enter a name for your device", parent=root)
    if name is None:
        return
    name = name.strip()
    if not name:
        messagebox.showerror("Add Device", "This is not my wonky code wonking, you didn't enter a name. Do it.", parent=root)
        return
    
    device_type = simpledialog.askstring("Device Type", "Please enter a type", parent=root)
    if device_type is None:
        return
    device_type = (device_type or "").strip() or "No type"
    
    existing_ids = {d.get("id") for d in devices}
    device_id = utils.make_id("hb")
    while device_id in existing_ids:
        device_id = utils.make_id("hb")

    create_device_dict = create_device_from_api(device_id, name, device_type)

    create_device_dict.setdefault("device_name", create_device_dict.get("name"))

    devices.append(create_device_dict)

    display_name = create_device_dict.get("device_name") or "(unnamed)"
    tick = "•"
    active_text = "Yes" if create_device_dict.get("active", True) else "No"
    tatree.insert("", "end", iid=create_device_dict["id"],
              values=(display_name, create_device_dict.get("streak", 0), tick, active_text))

    item_id = create_device_dict["id"]
    tatree.selection_set(item_id)
    tatree.focus(item_id)
    tatree.see(item_id)
    set_device_type(create_device_dict.get("device_type",""))

    refresh_total_device()
    save_data(devices)


def edit_btn_clicked():
    selected_items = tatree.selection()
    if len(selected_items) !=1:
        messagebox.showinfo("Too many", "Greedy", parent=root)
        return
    iid = selected_items[0]
    device = next((d for d in devices if d.get("id") == iid), None)
    if device is None:
        return
    
    name = simpledialog.askstring("Edit Device", "Please specify the Device name", initialvalue=device.get("name", ""), parent=root)
    if name is None:
        return
    name = name.strip()
    if not name:
        messagebox.showerror("Edit Device", "This is not my wonky code wonking, you didn't enter a name. Do it.", parent=root)
        return
    device["name"] = name
    tatree.set(iid, "name", name)
    
    device_type = simpledialog.askstring("Device Type", "Please enter the device type", initialvalue=device.get("device_type", ""), parent=root)
    if device_type is None:
        return
    device["device_type"] = device_type.strip() or "No device type"
    
    set_device_type(device["device_type"])
    save_data(devices)

def tgl_btn_clicked():
    selected_items = tatree.selection()
    if len(selected_items) !=1:
        messagebox.showinfo("Select one", "Please select exactly one device.", parent=root)
        return
    iid = selected_items[0]
    device = next((d for d in devices if d.get("id") == iid), None)
    if device is None:
        return
    device["active"] = not device.get("active", True)
    tatree.set(iid, "active", "Yes" if device["active"] else "No")

    save_data(devices)

def del_btn_clicked():
    selected_items = tatree.selection()
    if len(selected_items) !=1:
        messagebox.showinfo("We are showing you this", "You did something wrong, this is a feature not a bug", parent=root)
        return
    iid = selected_items[0]
    device = next((d for d in devices if d.get("id") == iid), None)
    if device is None:
        return
    else:
        ok = messagebox.askyesno("To delete or not to delete", "Are you sure you want to delete this device", parent=root)
        if not ok: return
        devices.remove(device)

    tatree.delete(iid)
    refresh_total_device()
    on_selection_change()
    save_data(devices)

def save_btn_clicked():
    try:
        save_data(devices)
    except Exception as e:
        messagebox.showerror("The wonky code is wonking :/", str(e), parent=root)
        return
    else:
        save_var.set("Saved just now")
        root.after(10000, lambda: save_var.set(""))
        
def refresh_device_list():
    global devices
    devices = load_data()
    for item in tatree.get_children():
        tatree.delete(item)
    for d in devices:
        display_name = d.get("device_name") or d.get("name") or "(unnamed)"
        tick = "✓" if today in d.get("history", []) else "•"
        active_text = "Yes" if d.get("active", True) else "No"
        tatree.insert("", "end", iid=d["id"], values=(display_name, d.get("streak", 0), tick, active_text))

    refresh_total_device()
    on_selection_change()
        
def on_import_json_clicked():
    paths = filedialog.askopenfilenames(
        title="Import Device JSON…",
        filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
    )
    if not paths:
        return

    summary = {"created": 0, "updated": 0, "no_change": 0}
    errors = []

    for p in paths:
        try:
            results = import_device_json(p)  
            for res in results:
                summary[res["action"]] = summary.get(res["action"], 0) + 1
        except Exception as e:
            errors.append(f"{p}: {e}")

    try:
        refresh_device_list()  
    except NameError:
        pass

    msg = f"Created: {summary['created']}\nUpdated: {summary['updated']}\nNo change: {summary['no_change']}"
    if errors:
        msg += f"\n\nErrors:\n- " + "\n- ".join(errors[:5])
        if len(errors) > 5:
            msg += f"\n… and {len(errors)-5} more"

    messagebox.showinfo("Import complete", msg)


def set_device_type(text: str):
    device_type_text.configure(state="normal")
    device_type_text.delete("1.0", "end")
    device_type_text.insert("1.0", text or "")
    device_type_text.configure(state="disabled")

root = tk.Tk()
tkfont.nametofont("TkDefaultFont").configure(family="Segoe UI", size=10)
tkfont.nametofont("TkTextFont").configure(family="Segoe UI", size=10)
tkfont.nametofont("TkHeadingFont").configure(family="Segoe UI", size=10, weight="bold")
tkfont.nametofont("TkMenuFont").configure(family="Segoe UI", size=10)
tkfont.nametofont("TkFixedFont").configure(family="Consolas", size=10)

root.title("OpTech Device Tracker")
root.geometry("800x800")
root.minsize(800, 800)

menubar = tk.Menu(root)
root.config(menu=menubar)
file_menu = tk.Menu(menubar)

toolbar = ttk.Frame(root)
toolbar.pack(side=tk.TOP, fill=tk.X)
btn_row = ttk.Frame(toolbar)
btn_row.pack()
add_btn = ttk.Button(btn_row,
                    text="Add Device",
                    command=add_btn_clicked,
                    cursor="hand2")
add_btn.pack(side=tk.LEFT, padx=16, pady=6)

edit_btn = ttk.Button(btn_row,
                     text="Edit",
                     state=tk.DISABLED,
                     command=edit_btn_clicked,
                     cursor="hand2")
edit_btn.pack(side=tk.LEFT, padx=16, pady=6)

tgl_btn = ttk.Button(btn_row,
                    text="Archive/Unarchive",
                    state=tk.DISABLED,
                    command=tgl_btn_clicked,
                    cursor="hand2")
tgl_btn.pack(side=tk.LEFT, padx=16, pady=6)

del_btn = ttk.Button(btn_row,
                    text="Delete",
                    state=tk.DISABLED,
                    command=del_btn_clicked,
                    cursor="hand2")
del_btn.pack(side=tk.LEFT, padx=16, pady=6)

save_btn = ttk.Button(btn_row,
                     text="Save",
                     command=save_btn_clicked,
                     cursor="hand2")
save_btn.pack(side=tk.LEFT, padx=16, pady=6)

import_btn = ttk.Button(btn_row,
                        text="Import JSON",
                        command=on_import_json_clicked,
                        cursor="hand2")
import_btn.pack(side=tk.LEFT, padx=16, pady=6)

def on_selection_change(event=None):
    selected_items = tatree.selection()

    if selected_items and len(selected_items) > 1:
        edit_btn.config(state=tk.DISABLED)
        tgl_btn.config(state=tk.DISABLED)
        del_btn.config(state=tk.DISABLED)

    elif selected_items and len(selected_items) == 1:
        edit_btn.config(state=tk.NORMAL)
        tgl_btn.config(state=tk.NORMAL)
        del_btn.config(state=tk.NORMAL)
    else:
        edit_btn.config(state=tk.DISABLED)
        tgl_btn.config(state=tk.DISABLED)
        del_btn.config(state=tk.DISABLED)

    if selected_items and len(selected_items) == 1:
        iid = selected_items[0]
        device = next((d for d in devices if d.get("id") == iid), None)
        set_device_type(device.get("device_type", "") if device else "")
    elif selected_items:
        set_device_type("Multiple items selected.")
    else:
        set_device_type("Select a device to see details.")


tablearea = ttk.Frame(root)
tablearea.pack(fill=tk.BOTH, expand=True)
columns = ("name", "streak", "today", "active")
tatree = ttk.Treeview(tablearea, columns=columns, show="headings")
tatree.heading("name", text="Name")
tatree.heading("streak", text="Streak")
tatree.heading("today", text="Today")
tatree.heading("active", text="Active")
tatree.column("name",   width=200, anchor=tk.W, stretch=True)
tatree.column("streak", width=90,  anchor=tk.CENTER, stretch=False)
tatree.column("today",  width=90,  anchor=tk.CENTER, stretch=False)
tatree.column("active", width=110, anchor=tk.CENTER, stretch=False)
scrollbar = ttk.Scrollbar(tablearea, orient="vertical", command=tatree.yview)
tatree.configure(yscrollcommand=scrollbar.set)
for d in devices:
    display_name = d.get("device_name") or d.get("name") or "(unnamed)"
    tick = "✓" if today in d.get("history", []) else "•"
    active_text = "Yes" if d.get("active", True) else "No"
    tatree.insert("", "end", iid=d["id"], values=(display_name, d.get("streak", 0), tick, active_text))


details = ttk.LabelFrame(root, text="Details")
details.pack(fill=tk.X, padx=8, pady=6)

device_type_text = tk.Text(details, height=5, wrap="word", borderwidth=0)
details_font = tkfont.Font(family="Segoe UI", size=10)
device_type_text.configure(state="disabled", font=details_font)
device_type_text.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8, pady=6)
device_type_scroll = ttk.Scrollbar(details, orient="vertical", command=device_type_text.yview)
device_type_text.configure(yscrollcommand=device_type_scroll.set)
device_type_scroll.pack(side=tk.RIGHT, fill=tk.Y)
tatree.bind("<<TreeviewSelect>>", on_selection_change)
on_selection_change()

tatree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

statusbar = ttk.Frame(root)
statusbar.pack( side=tk.BOTTOM, fill=tk.X)
save_var = tk.StringVar()
ttk.Label(statusbar, textvariable=save_var, anchor="w").pack(side=tk.RIGHT, padx=8, pady=4)
total_var = tk.StringVar()
ttk.Label(statusbar, textvariable=total_var, anchor="w").pack(side=tk.LEFT, padx=8, pady=4)

def refresh_total_device():
    total_var.set(f"Total Devices: {len(devices)}")

refresh_total_device()

menubar.add_cascade(
    label="File",
    menu=file_menu,
    underline=0
)

file_menu.add_command(
    label="Exit",
    command=root.destroy,
)


root.mainloop()