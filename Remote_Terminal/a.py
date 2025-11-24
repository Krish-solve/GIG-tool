import tkinter as tk
import sys
# sys.path.append("/userdata/Remote_Terminal/pymodbus_pkg")
# sys.path.append("/userdata/Remote_Terminal/pillow_pkg")
# sys.path.append("/userdata/Remote_Terminal/pyserial_pkg")
# sys.path.append("/userdata/Remote_Terminal/kivy_pkg")

from pymodbus.client.sync  import ModbusSerialClient 
from pymodbus.exceptions import ModbusException as exception
from tkinter import ttk,messagebox
from PIL import Image, ImageTk
import tkinter.font as tkfont
import struct ,os,sys
import serial.tools.list_ports
from datetime import datetime
import ctypes
import time
import threading
# import glob
now = datetime.now()
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except:
    pass
root = tk.Tk()
root.geometry("1280x800")  # Wider window for spacing
root.title("Remote Terminal")
bgcolor="#f5f5dc"
topbar="#444444"
maincolor="#999999"
textcolor="#000000"
# Configure root for resizing
root.grid_rowconfigure(1, weight=1)
root.grid_columnconfigure(0, weight=1)
cf = tkfont.Font(family="Comfortaa", size=8, weight="bold")
root.option_add("*Font", cf)
# --- Header Frame ---
header_frame = tk.Frame(root, bg=topbar, height=50)
header_frame.grid(row=0, column=0, sticky="ew")
header_frame.grid_propagate(False)
te=[]
re=[]
# Port, Slave ID, Address
connect=False
def open_connection_frame(event=None):
    global port_entry, baud_rate_var, parity_var, slave_id_entry, bytesize, stopbit,connection_frame,connected,ports
    if 'connection_frame' in globals() and connection_frame.winfo_exists():
        connection_frame.lift()  # Bring existing window to front
        return
    connection_frame = tk.Toplevel(root)
    connection_frame.title("Connection Setup")
    connection_frame.geometry("800x250")
    connection_frame.resizable(False, False)
    # --- Baud Rate (Radio Buttons) ---
    baud_rate_var = tk.StringVar(value="9600")
    baud_frame = tk.LabelFrame(connection_frame, text="Bard Rate")
    baud_frame.grid(row=0, column=0, padx=15, pady=10, sticky="n")
    baud_rates = ["4800","9600","14400","19200","28800","38400","57600","76800","115200"]
    for i, rate in enumerate(baud_rates):
        r = tk.Radiobutton(baud_frame, text=rate, variable=baud_rate_var, value=rate)
        r.grid(row=i % 3, column=i // 3, sticky="w", padx=5, pady=2)
    parity_var = tk.StringVar(value="N")
    parity_frame = tk.LabelFrame(connection_frame, text="Parity")
    parity_frame.grid(row=0, column=1, padx=15, pady=10, sticky="n")
    parities = [("None", "N"), ("Even", "E"), ("Odd", "O")]
    for i, (text, val) in enumerate(parities):
        r = tk.Radiobutton(parity_frame, text=text, variable=parity_var, value=val)
        r.pack(anchor="w", padx=5, pady=2)
    port_slave_frame = tk.Frame(connection_frame)
    port_slave_frame.grid(row=0, column=2, padx=15, pady=10, sticky="n")
    port_frame = tk.LabelFrame(port_slave_frame, text="PC Port")
    port_frame.pack(anchor="w", pady=(0, 10))
    # ports = glob.glob('/dev/ttyUSB*') + glob.glob('/dev/ttyS*') + glob.glob('/dev/ttyACM*')    
    ports = [port.device for port in serial.tools.list_ports.comports()]
    ports=list(ports)
    # print("Ports----",ports)
    port_entry = ttk.Combobox(port_frame, values=ports, state="normal", width=10)
    port_entry.current(0)
    print("Port---",port_entry)
    port_entry.pack(padx=5, pady=5)
    slave = tk.LabelFrame(port_slave_frame, text="Slave ID")
    slave.pack(anchor="w")
    slave_id_entry = ttk.Combobox(slave,values=[1,2,3,5,9,16],state="normal",width=10)
    slave_id_entry.set(1)
    slave_id_entry.pack(padx=5, pady=5)
    # bind all keys
    def key_handler(event):
        key = event.char
        # Baud rate shortcuts
        key_to_baud = {
            "1":"9600",
            "2": "14400",
            "3": "19200",
            "4": "38400",
            "0": "115200"
        }
        if key in key_to_baud:
            baud_rate_var.set(key_to_baud[key])
            print(f"Selected baud rate: {baud_rate_var.get()}")
        key_to_slave = {
             "1": 1,
             "5": 2,
             "6": 3,
             "7": 5,
             "8": 9,
             "0": 16,
         }
        if key in key_to_slave:
            slave_id_entry.set(key_to_slave[key])
            print(f"Selected Slave ID: {slave_id_entry.get()}")
    root.bind("<Key>", key_handler)
    bytesize_stopbit = tk.Frame(connection_frame)
    bytesize_stopbit.grid(row=0, column=3, padx=10, pady=10, sticky="n")
    byte_size = tk.LabelFrame(bytesize_stopbit, text="DataBits")
    byte_size.pack(anchor="w", pady=(0, 10))
    bytesize = ttk.Combobox(byte_size, values=["5", "6", "7", "8"], state="readonly", width=10)
    bytesize.current(3)
    bytesize.pack(padx=5, pady=5)
    stopbit_frame = tk.LabelFrame(bytesize_stopbit, text="StopBit")
    stopbit_frame.pack(anchor="w")
    stopbit = ttk.Combobox(stopbit_frame, values=["1", "2"], state="readonly", width=10)
    stopbit.current(0)
    stopbit.pack(padx=5, pady=5)
    # --- Connect Button Centered ---
    connect_button = tk.Button(connection_frame, text="Connect", width=10, height=2,command=connect_fun)
    connect_button.grid(row=1, column=0, columnspan=4, pady=10)
    connection_frame.grid_columnconfigure(0, weight=1)
    connection_frame.grid_columnconfigure(1, weight=1)
    connection_frame.grid_columnconfigure(2, weight=1)
    connection_frame.grid_columnconfigure(3, weight=1)



def resourse_path(relative_path):
    try:
        base_path=sys._MEIPASS
    except:
        base_path=os.path.abspath(".")
    return os.path.join(base_path,relative_path)
def on_key(event):
    # Print event info for debugging
    # print(event.keysym, event.state)
    if event.keysym == 'grave':
        open_connection_frame()

root.bind_all("<KeyPress>", on_key)

# file_img_path=resourse_path("/userdata/Remote_Terminal/images/settings.png")
file_img_path=resourse_path("images/settings.png")
file_img = Image.open(file_img_path)
file_img=file_img.resize((24,25))
file_icon = ImageTk.PhotoImage(file_img)
file_insert=tk.Label(header_frame,image=file_icon,cursor="hand2")
file_insert.image=file_icon
file_insert.grid(row=0,column=0,pady=5,padx=10)
file_insert.bind("<Button-1>",lambda e: open_connection_frame())
# logo_img=resourse_path("/userdata/Remote_Terminal/images/new_icon.png")
logo_img=resourse_path("images/new_icon.png")

output_path = "new_ico.ico"
# Delete if exists
if os.path.exists(output_path):
    os.remove(output_path)
connected=False
client=None
if connected==False:
    # dis_connect_img_path=resourse_path("/userdata/Remote_Terminal/images/Screenshot 2025-05-24 094416.png")
    dis_connect_img_path=resourse_path("images/Screenshot 2025-05-24 094416.png")
    dis_connect_img = Image.open(dis_connect_img_path)
    dis_connect_img=dis_connect_img.resize((25,25))
    dis_connect_icon = ImageTk.PhotoImage(dis_connect_img)
    dis_connect_insert=tk.Label(header_frame,image=dis_connect_icon,cursor="hand2")
    dis_connect_insert.image=dis_connect_icon
    dis_connect_insert.grid(row=0,column=2,pady=10,padx=10)
    dis_connect_insert.bind("<Button-1>",lambda e: showsetting())

def showsetting():
    messagebox.showinfo("Connection","click the setting and make connection")
# --- Main Content Area ---
main_frame = tk.Frame(root)
main_frame.grid(row=1, column=0, sticky="nsew")
main_frame.config(bg=maincolor)
main_frame.grid_rowconfigure(0, weight=1)
main_frame.grid_rowconfigure(1, weight=1)
main_frame.grid_columnconfigure(0, weight=1)
main_frame.grid_columnconfigure(1, weight=1)
def rgb(value):
    if len(value)!=3:
        messagebox.showwarning("color","the color is in RGBA format")
    return "#%02x%02x%02x" % value
#--------communication-------------
def calculate_crc(data: bytes) -> bytes:
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc.to_bytes(2, byteorder='little')
formatted=""
def build_modbus_read_request(slave_id, function_code, address, quantity):
    global formatted
    frame = bytearray()
    formatted = now.strftime("%Y-%m-%d %H:%M:%S")
    frame.append(slave_id)
    frame.append(function_code)
    frame += address.to_bytes(2, byteorder='big')
    frame += quantity.to_bytes(2, byteorder='big')
    crc = calculate_crc(frame)
    frame += crc
    hex_frame = ' '.join(f'{byte:02X}' for byte in frame)
    print("Sending (Tx):", hex_frame)
    te.append(hex_frame)
    print("ttt-",formatted)
    return frame
def reconstruct_rx_frame(slave_id, function_code, registers):
    frame = bytearray()
    frame.append(slave_id)
    frame.append(function_code)
    byte_count = len(registers) * 2
    frame.append(byte_count)
    for reg in registers:
        frame += reg.to_bytes(2, byteorder='big')
    crc = calculate_crc(frame)
    frame += crc
    hex_frame = ' '.join(f'{b:02X}' for b in frame)
    print("Rx==",hex_frame)
    return hex_frame
def reconstruct_rx_frame_bits(slave_id, function_code, bits):
    frame = bytearray()
    frame.append(slave_id)
    frame.append(function_code)
    bit_data = bytearray()
    byte = 0
    for i, bit in enumerate(bits):
        if bit:
            byte |= (1 << (i % 8))
        if (i % 8 == 7) or (i == len(bits) - 1):
            bit_data.append(byte)
            byte = 0
    frame.append(len(bit_data))  # Byte count
    frame += bit_data
    crc = calculate_crc(frame)
    frame += crc
    hex_frame = ' '.join(f'{b:02X}' for b in frame)
    print("Rx (bits)==", hex_frame)
    return hex_frame
terminal_window=None
def terminal():
    global terminal_window,formatted
    if terminal_window is not None and terminal_window.winfo_exists():
        terminal_window.lift()
        return
    terminal_window = tk.Toplevel(root)
    terminal_window.title("Communication")
    terminal_window.geometry("600x400")
    canvas = tk.Canvas(terminal_window)
    scrollbar = tk.Scrollbar(terminal_window, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    scrollable_frame = tk.Frame(canvas)
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    com_tit=tk.Label(scrollable_frame,text="--Frame--")
    com_tit.grid(row=0,column=0)
    time_tit=tk.Label(scrollable_frame,text="--Date & Time--")
    time_tit.grid(row=0,column=1)
    row = 1
    for i in range(len(te)):
        tx_label = tk.Label(scrollable_frame, text=f"Tx: {te[i]}", fg="blue", anchor='w', justify='left')
        tx_label.grid(row=row, column=0, sticky='w', padx=10)
        tk_time=tk.Label(scrollable_frame,text=formatted)
        tk_time.grid(row=row,column=1,sticky="w",padx=10)
        row += 1
        if i < len(re):
            rx_label = tk.Label(scrollable_frame, text=f"Rx: {re[i]}", fg="green", anchor='w', justify='left')
            rx_label.grid(row=row, column=0, sticky='w', padx=10)
            row += 1
#--------connect----------
show_text=""
show_out_text=""
show_dig_val=""
if connected==False:
    root.unbind_all("<Return>")
def connect_fun(event=None):
    global client, connected, selected_settings,show_text,show_out_text,show_dig_val,tot_poll,ports
    print(baud_rate_var.get(),port_entry.get(),slave_id_entry.get())
    try:
        if connected==True:
            root.unbind_all("<Return>")
        print("SELECTED--------",selected_board)
        selected_settings = {
            "port": port_entry.get(),
            "baudrate": int(baud_rate_var.get()),
            "parity": parity_var.get(),
            "slave_id": int(slave_id_entry.get()),
            "bytesize": int(bytesize.get()),
            "stopbits": int(stopbit.get())
        }
        # globals()["selected_settings"] = selected_settingss
        client = ModbusSerialClient(
            method='rtu',
            port=selected_settings["port"],
            baudrate=selected_settings["baudrate"],
            parity=selected_settings["parity"],
            bytesize=selected_settings["bytesize"],
            stopbits=selected_settings["stopbits"],
            timeout=1
        )
      
        if client.connect():
            connected = True
            if connected==True:
                root.unbind_all("<Return>")
            tot_poll=True
            if tot_poll==True:
                blub_insert.bind("<Button-1>",lambda e:star_poll())

            # connect_button.config(bg="lightblue")
            print("Connected to Modbus device")
            messagebox.showinfo("connect","connected successfully")
            print("Brfore",selected_settings)
        else:
            raise messagebox.showerror("Error response.","Check the connection")
            # print("Connection failed")
        
        if connected==True:
            root.unbind_all("<Return>")
            print("Connected Successfully")
            connect_img_path=resourse_path("images/Screenshot 2025-05-24 094405.png")
            connect_img = Image.open(connect_img_path)
            connect_img=connect_img.resize((25,25))
            connect_icon = ImageTk.PhotoImage(connect_img)
            connect_insert=tk.Label(header_frame,image=connect_icon,cursor="hand2")
            connect_insert.image=connect_icon
            connect_insert.grid(row=0,column=2,pady=10,padx=10)
            connect_insert.bind("<Button-1>",lambda e: disconnect())
            for r, rate in zip(radio_buttons, select_rates):
                if selected_board =="RT-M26" :
                    if rate!="RT-M26":
                        r.config(state="disabled")
                elif selected_board=="RT-M16":
                    if rate!="RT-M16":
                        r.config(state="disabled")
                elif selected_board=="RT-M14":
                    if rate!="RT-M14":
                        r.config(state="disabled")
                else:
                    if rate!="RT-D16":
                        r.config(state="disabled")
            #analog_connect_show--------
            all_regs=[]
            for l in range(2):
                # Read 2 registers (36+l, 36+l+1)
                device_result = client.read_holding_registers(0 + l, 1,unit=int(selected_settings["slave_id"]))
                print("ckecking",device_result)
                if selected_board=="RT-D16":
                    print("entered")
                    device_result = client.read_holding_registers(0 + l, 1,unit=int(selected_settings["slave_id"]))
                elif selected_board=="RT-M14":
                    print("selected-",selected_board)
                    device_result = client.read_holding_registers(18 + l, 1,unit=int(selected_settings["slave_id"]))
                else:
                    device_result = client.read_holding_registers(36 + l, 1,unit=int(selected_settings["slave_id"]))
                if device_result.isError():
                    raise messagebox.showerror("Error response.","Check the Connection")
                print(device_result.registers)
                all_regs.extend(device_result.registers)
            if len(all_regs) == 2:
                high = all_regs[1]
                low = all_regs[0]
                combined = (high << 16) | low
                print(f"Combined 32-bit value: {combined}")
            if device_result and not device_result.isError():
                device_val.set(combined)
            else:
                print("Failed to read holding register")
            if selected_board == "RT-M26":
                
    except:
        print("Not Connectd---")
        messagebox("Connection Error")
          
#----------------Analog Frame-----------------------------------------
def create_analog_input_frame(main_frame,count=8):
    global analog_input, combobox, value_label, unit_label, unit_map,  read_button
    analog_input = tk.Frame(main_frame,  borderwidth=1, relief="sunken")
    analog_input.grid(row=0, column=0, sticky="nsew", padx=10, pady=5)
    analog_input.config(bg=rgb((245, 245, 220)))
    for col in range(4):
        analog_input.grid_columnconfigure(col, weight=1)
    combobox = []
    value_label = []
    unit_label = []
    def update_label(index):
        selected_type = combobox[index].get()
        unit_label[index].config(text=unit_map.get(selected_type, "°C"))
    for i in range(count):
        row = i + 1
        tk.Label(analog_input, text=f"Analog IN-{i+1}",bg=rgb((245, 245, 220))).grid(row=row, column=0, padx=5, pady=5, sticky="w")
        cb = ttk.Combobox(
            analog_input,
            values=["Voltage", "Current", "Resistor", "NTC-10K", "NTC-20K", "PT-1000","Digital"],
            state="readonly",
            width=10
        )
        combo_boxes.append(cb)
        # cb.set("Voltage")
        cb.grid(row=row, column=1, padx=5, pady=5)
        cb.bind("<<ComboboxSelected>>", lambda event, idx=i: update_label(idx))
        combobox.append(cb)
        vl = tk.Label(analog_input, text="0.00", width=10, anchor="e",bg="lightgrey")
        vl.grid(row=row, column=2, padx=5, pady=5)
        value_label.append(vl)
        ul = tk.Label(analog_input, text=unit_map[" "],bg=rgb((245, 245, 220)))
        ul.grid(row=row, column=3, padx=5, pady=5)
        unit_label.append(ul)
        if count==4:
            read_button = tk.Button(analog_input, text="Read", width=10, command=lambda: poll_analog_inputs_RT_M14())
            read_button.grid(row=5, column=2, pady=10)
        else:
            read_button = tk.Button(analog_input, text="Read", width=10, command=lambda:poll_analog_inputs())
            read_button.grid(row=9, column=2, pady=10)
#-------analog input-------
unit_map = {
        " ":" ",
        "Voltage": "V",
        "Current": "mA",
        "Resistor": "Ω",
        "NTC-20K": "°C",
        "NTC-10K": "°C",
        "PT-1000": "°C",
        "Digital":"D"
    }

combo_boxes = []  # global list accessible to both key_press and create_analog_input_frame
def key_press(event=None):
    key_to_cb = {
        "q": "Voltage",
        "w": "Digital",

    }
    key = event.char.lower()
    if key in key_to_cb:
        new_value = key_to_cb[key]
        # Apply the new value to all comboboxes
        for i, cb in enumerate(combo_boxes):
            cb.set(new_value)
            # Update corresponding unit label if it exists
            if i < len(unit_label):
                unit_label[i].config(text=unit_map.get(new_value, "°C"))
def regs_to_float(a, b="ABCD"):
    a1, a2 = a
    x1 = a1.to_bytes(2, byteorder="big")
    x2 = a2.to_bytes(2, byteorder="big")
    if b == "ABCD":
        r = x1 + x2
    elif b == "DCBA":
        r = x2[::-1] + x1[::-1]
    elif b == "BADC":
        r = x1[::-1] + x2[::-1]
    else:
        raise ValueError(f"Unsupported byte order: {b}")
    print("r",r)
    return struct.unpack(">f", r)[0]
#------------------analog_polling------------------------
def poll_analog_inputs():
    try:
        slave_id = int( selected_settings["slave_id"])
        print(slave_id)
        analog_start_address = 8
        write_address = 0
        for i in range(8):
            selected_type = combobox[i].get()
            selected.append(selected_type)
            value_add = {
                "Voltage": 0,
                "Current": 1,
                "Resistor": 2,
                "NTC-10K": 3,
                "NTC-20K": 4,
                "PT-1000": 5,
                "Digital":6,
            }.get(selected_type, None)
            if value_add is None:
                print("Unknown type selected")
                continue
            client.write_register(write_address + i, value_add,unit=slave_id)
            unit_label[i].config(text=unit_map.get(selected_type, ""))
        for i in range(8):
            print("i",i)
            print("i*2",i+analog_start_address+i*2)
            result = client.read_holding_registers(analog_start_address + i * 2, 2,unit=slave_id)
            if result.isError():
                    messagebox.showerror("Error response.","Check the Connection")
                    break
            build_modbus_read_request(selected_settings["slave_id"],3,analog_start_address+i*2,2)
            if not result.isError():
                rx_hex = reconstruct_rx_frame(selected_settings["slave_id"], 3, result.registers)
                re.append(rx_hex)
            else:
                re.append("Error")
            print(result.registers)
            if result.isError():
                print(f"Error reading input {i+1}")
                continue
            float_value = regs_to_float(result.registers, "ABCD")
            # value_label[i].config(text=f"{float_value:.2f}")
            float_digit=round(float_value,2)
            print("float-fun",regs_to_float)
            print("float-value",float_digit)
            selected1_type=selected[i]
            print("Selected_type-out",selected1_type)
            if selected1_type=="Digital" and float(float_digit)==0.0:
                print("Selected_type-in",selected_type)
                print("digit-low")
                value_label[i].config(text="Low")
            elif selected1_type=="Digital" and float(float_digit)==1.0:
                print("digit-high")
                value_label[i].config(text="High")
            else:
                print("normal")
                value_label[i].config(text=f"{float_value:.2f}")
    except Exception as e:
        print("Error in polling:", e)