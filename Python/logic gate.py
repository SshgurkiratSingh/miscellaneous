import tkinter as tk
from PIL import Image, ImageTk

class LogicGateGUI:
    def __init__(self, master):
        self.master = master
        master.title("Digital Logic Gates")

        # Load images for toggle switches
        self.toggle_on_image = ImageTk.PhotoImage(Image.open("toggle_on.png").resize((50, 50)))  # Resize image
        self.toggle_off_image = ImageTk.PhotoImage(Image.open("toggle_off.png").resize((50, 50)))  # Resize image

        # Load images for logic gates with correct file extensions
        self.gate_images = {
            "AND": ImageTk.PhotoImage(Image.open("AND GATE.jpg")),
            "OR": ImageTk.PhotoImage(Image.open("OR GATE.jpeg")),
            "NOT": ImageTk.PhotoImage(Image.open("NOT GATE.jpeg")),
            "NAND": ImageTk.PhotoImage(Image.open("NAND GATE.jpeg")),
            "NOR": ImageTk.PhotoImage(Image.open("NOR GATE.jpeg")),
            "XOR": ImageTk.PhotoImage(Image.open("XOR GATE.jpeg")),
            "XNOR": ImageTk.PhotoImage(Image.open("XNOR GATE.jpeg")),
        }

        # Load images for LED indicators
        self.led_on_image = ImageTk.PhotoImage(Image.open("LED_ON.jpeg").resize((50, 50)))
        self.led_off_image = ImageTk.PhotoImage(Image.open("LED_OFF.jpeg").resize((50, 50)))

        self.input_a = False
        self.input_b = False

        # Create labels for toggle switches
        self.toggle_a_label = tk.Label(master, image=self.toggle_off_image, cursor="hand2")
        self.toggle_a_label.bind("<Button-1>", self.toggle_a)
        self.toggle_a_label.pack(pady=10)

        self.toggle_b_label = tk.Label(master, image=self.toggle_off_image, cursor="hand2")
        self.toggle_b_label.bind("<Button-1>", self.toggle_b)
        self.toggle_b_label.pack(pady=10)

        # Create a frame for gate image and LED indicator
        self.gate_frame = tk.Frame(master)
        self.gate_frame.pack(pady=10)

        # Add label for gate image
        self.gate_label = tk.Label(self.gate_frame, image=self.gate_images["AND"])  # Default to AND gate
        self.gate_label.pack(side=tk.LEFT)

        # Add label for LED indicator
        self.led_label = tk.Label(self.gate_frame, image=self.led_off_image)  # Default to LED OFF
        self.led_label.pack(side=tk.LEFT, padx=10)

        self.output_label = tk.Label(master, text="Output: OFF", bg="red", width=20)
        self.output_label.pack(pady=10)

        self.gate_type = tk.StringVar(value="AND")
        self.and_button = tk.Radiobutton(master, text="AND Gate", variable=self.gate_type, value="AND", command=self.update_output)
        self.or_button = tk.Radiobutton(master, text="OR Gate", variable=self.gate_type, value="OR", command=self.update_output)
        self.not_button = tk.Radiobutton(master, text="NOT Gate", variable=self.gate_type, value="NOT", command=self.update_output)
        self.nand_button = tk.Radiobutton(master, text="NAND Gate", variable=self.gate_type, value="NAND", command=self.update_output)
        self.nor_button = tk.Radiobutton(master, text="NOR Gate", variable=self.gate_type, value="NOR", command=self.update_output)
        self.xor_button = tk.Radiobutton(master, text="XOR Gate", variable=self.gate_type, value="XOR", command=self.update_output)
        self.xnor_button = tk.Radiobutton(master, text="XNOR Gate", variable=self.gate_type, value="XNOR", command=self.update_output)

        self.and_button.pack()
        self.or_button.pack()
        self.not_button.pack()
        self.nand_button.pack()
        self.nor_button.pack()
        self.xor_button.pack()
        self.xnor_button.pack()

    def toggle_a(self, event):
        self.input_a = not self.input_a
        self.update_toggle_image(self.toggle_a_label, self.input_a)
        self.update_output()

    def toggle_b(self, event):
        self.input_b = not self.input_b
        self.update_toggle_image(self.toggle_b_label, self.input_b)
        self.update_output()

    def update_toggle_image(self, label, state):
        if state:
            label.config(image=self.toggle_on_image)
        else:
            label.config(image=self.toggle_off_image)

    def update_output(self):
        a = self.input_a
        b = self.input_b
        gate = self.gate_type.get()

        # Update the gate image based on the selected gate
        self.gate_label.config(image=self.gate_images[gate])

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

        self.output_label.config(text=f"Output: {'ON' if output else 'OFF'}", bg="green" if output else "red")

        # Update the LED indicator based on the output
        self.led_label.config(image=self.led_on_image if output else self.led_off_image)

if __name__ == "__main__":
    root = tk.Tk()
    gui = LogicGateGUI(root)
    root.mainloop()
