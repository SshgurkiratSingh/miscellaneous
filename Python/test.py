import tkinter as tk
from PIL import Image, ImageTk
import serial
import threading
import time
import queue


class LogicGateGUI:
    def __init__(self, master):
        self.master = master
        master.title("Digital Logic Gates + Hardware Status")

        # --------------------
        # 1) LOAD IMAGES
        # --------------------
        def load_image(path, size=None):
            try:
                img = Image.open(path)
                if size:
                    img = img.resize(size)
                return ImageTk.PhotoImage(img)
            except Exception as e:
                print(f"Error loading image {path}: {e}")
                return None  # You might want to set a default image here

        # Load images for toggle switches
        self.toggle_on_image = load_image("toggle_on.png", (50, 50))
        self.toggle_off_image = load_image("toggle_off.png", (50, 50))

        # Load images for logic gates
        gate_filenames = {
            "AND": "AND GATE.jpg",
            "OR": "OR GATE.jpeg",
            "NOT": "NOT GATE.jpeg",
            "NAND": "NAND GATE.jpeg",
            "NOR": "NOR GATE.jpeg",
            "XOR": "XOR GATE.jpeg",
            "XNOR": "XNOR GATE.jpeg",
        }
        self.gate_images = {}
        for gate, filename in gate_filenames.items():
            self.gate_images[gate] = load_image(filename)

        # Load images for LED indicators
        self.led_on_image = load_image("LED_ON.jpeg", (50, 50))
        self.led_off_image = load_image("LED_OFF.jpeg", (50, 50))

        # --------------------
        # 2) INITIAL STATES
        # --------------------
        self.input_a = False
        self.input_b = False

        # --------------------
        # 3) TOGGLE SWITCHES
        # --------------------
        self.toggle_a_label = tk.Label(
            master, image=self.toggle_off_image, cursor="hand2")
        self.toggle_a_label.bind("<Button-1>", self.toggle_a)
        self.toggle_a_label.pack(pady=5)

        self.toggle_b_label = tk.Label(
            master, image=self.toggle_off_image, cursor="hand2")
        self.toggle_b_label.bind("<Button-1>", self.toggle_b)
        self.toggle_b_label.pack(pady=5)

        # --------------------
        # 4) GATE & LED FRAME
        # --------------------
        self.gate_frame = tk.Frame(master)
        self.gate_frame.pack(pady=5)

        self.gate_label = tk.Label(
            self.gate_frame, image=self.gate_images.get("AND"))  # Default to AND gate
        self.gate_label.pack(side=tk.LEFT)

        # Simulated (software) LED for logic gate output
        self.software_led_label = tk.Label(
            self.gate_frame, image=self.led_off_image)
        self.software_led_label.pack(side=tk.LEFT, padx=10)

        # Output label text
        self.output_label = tk.Label(
            master, text="Output: OFF", bg="red", width=20)
        self.output_label.pack(pady=5)

        # --------------------
        # 5) RADIO BUTTONS FOR GATES
        # --------------------
        self.gate_type = tk.StringVar(value="AND")
        self.and_button = tk.Radiobutton(
            master, text="AND Gate",  variable=self.gate_type, value="AND",  command=self.update_output)
        self.or_button = tk.Radiobutton(
            master, text="OR Gate",   variable=self.gate_type, value="OR",   command=self.update_output)
        self.not_button = tk.Radiobutton(
            master, text="NOT Gate",  variable=self.gate_type, value="NOT",  command=self.update_output)
        self.nand_button = tk.Radiobutton(
            master, text="NAND Gate", variable=self.gate_type, value="NAND", command=self.update_output)
        self.nor_button = tk.Radiobutton(
            master, text="NOR Gate",  variable=self.gate_type, value="NOR",  command=self.update_output)
        self.xor_button = tk.Radiobutton(
            master, text="XOR Gate",  variable=self.gate_type, value="XOR",  command=self.update_output)
        self.xnor_button = tk.Radiobutton(
            master, text="XNOR Gate", variable=self.gate_type, value="XNOR", command=self.update_output)

        self.and_button.pack()
        self.or_button.pack()
        self.not_button.pack()
        self.nand_button.pack()
        self.nor_button.pack()
        self.xor_button.pack()
        self.xnor_button.pack()

        # --------------------
        # 6) HARDWARE LED INDICATOR
        # --------------------
        # Additional label for displaying the real hardware status from Arduino
        self.hardware_status_label = tk.Label(
            master, text="Hardware AND Gate Output:", font=('Arial', 10, 'bold'))
        self.hardware_status_label.pack(pady=(10, 0))

        self.hardware_led_label = tk.Label(master, image=self.led_off_image)
        self.hardware_led_label.pack(pady=5)

        # --------------------
        # 7) SET UP SERIAL READER
        # --------------------
        # NOTE: Adjust the serial port name to match your own system!
        try:
            self.serial_port = serial.Serial("/dev/ttyUSB0", 9600, timeout=1)
            print("Serial port opened successfully.")
        except Exception as e:
            self.serial_port = None
            print(
                f"Could not open serial port. Check your connection or port name. Error: {e}")

        # Initialize a queue for thread-safe communication
        self.queue = queue.Queue()

        # If serial is open, start reading the hardware state in the background
        if self.serial_port and self.serial_port.is_open:
            self.read_hardware_status()
            self.master.after(100, self.process_queue)

    # --------------------
    # TOGGLE SWITCH METHODS
    # --------------------
    def toggle_a(self, event):
        self.input_a = not self.input_a
        self.update_toggle_image(self.toggle_a_label, self.input_a)
        self.update_output()

    def toggle_b(self, event):
        self.input_b = not self.input_b
        self.update_toggle_image(self.toggle_b_label, self.input_b)
        self.update_output()

    def update_toggle_image(self, label, state):
        if state and self.toggle_on_image:
            label.config(image=self.toggle_on_image)
        elif not state and self.toggle_off_image:
            label.config(image=self.toggle_off_image)

    # --------------------
    # SOFTWARE LOGIC UPDATE
    # --------------------
    def update_output(self):
        a = self.input_a
        b = self.input_b
        gate = self.gate_type.get()

        # Update gate image
        if self.gate_label and self.gate_images.get(gate):
            self.gate_label.config(image=self.gate_images[gate])

        # Compute output in software
        if gate == "AND":
            output = a and b
        elif gate == "OR":
            output = a or b
        elif gate == "NOT":
            output = not a  # Only input A is considered for NOT gate
        elif gate == "NAND":
            output = not (a and b)
        elif gate == "NOR":
            output = not (a or b)
        elif gate == "XOR":
            output = a ^ b
        elif gate == "XNOR":
            output = not (a ^ b)
        else:
            output = False  # Default case

        # Update software LED
        self.output_label.config(
            text=f"Output: {'ON' if output else 'OFF'}",
            bg="green" if output else "red"
        )
        if self.software_led_label:
            self.software_led_label.config(
                image=self.led_on_image if output else self.led_off_image
            )

    # --------------------
    # HARDWARE STATUS READER
    # --------------------
    def read_hardware_status(self):
        """Continuously read the hardware state from Arduino and update the LED indicator."""
        def _read_serial():
            while True:
                if self.serial_port.in_waiting > 0:
                    try:
                        line = self.serial_port.readline().decode("utf-8").strip()
                        self.queue.put(line)
                    except Exception as e:
                        print(f"Error reading serial data: {e}")
                time.sleep(0.1)

        # Run the reading on a separate thread so it doesn't block the GUI
        t = threading.Thread(target=_read_serial, daemon=True)
        t.start()

    def process_queue(self):
        """Process items in the queue and update the hardware LED."""
        try:
            while True:
                line = self.queue.get_nowait()
                if line == "1":
                    if self.hardware_led_label and self.led_on_image:
                        self.hardware_led_label.config(image=self.led_on_image)
                else:
                    if self.hardware_led_label and self.led_off_image:
                        self.hardware_led_label.config(
                            image=self.led_off_image)
        except queue.Empty:
            pass
        self.master.after(100, self.process_queue)


if __name__ == "__main__":
    root = tk.Tk()
    gui = LogicGateGUI(root)
    root.mainloop()
