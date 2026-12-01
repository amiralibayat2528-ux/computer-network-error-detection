import tkinter as tk
from tkinter import messagebox
import random

def clean_bits(value):
    return "".join(value.split())

def valid_binary(value):
    return bool(value) and all(ch in "01" for ch in value)

def ones_complement_checksum(data, word_size=8):
    # Split into 8-bit words; pad the final word on the right if needed.
    bits = data
    if len(bits) % word_size:
        bits += "0" * (word_size - len(bits) % word_size)

    total = 0
    for i in range(0, len(bits), word_size):
        total += int(bits[i:i + word_size], 2)

    # One's-complement addition: wrap carries around.
    while total >> word_size:
        total = (total & ((1 << word_size) - 1)) + (total >> word_size)

    checksum = (~total) & ((1 << word_size) - 1)
    return format(checksum, f"0{word_size}b")

def verify_checksum(data, checksum, word_size=8):
    if len(checksum) != word_size:
        return False
    bits = data
    if len(bits) % word_size:
        bits += "0" * (word_size - len(bits) % word_size)

    total = int(checksum, 2)
    for i in range(0, len(bits), word_size):
        total += int(bits[i:i + word_size], 2)

    while total >> word_size:
        total = (total & 255) + (total >> 8)

    return total == 255

class ChecksumApp:
    def __init__(self, root):
        self.root = root
        root.title("Binary Checksum Concept Simulator")
        root.geometry("720x470")
        root.resizable(False, False)
        root.configure(bg="#f4f4f4")

        tk.Label(root, text="Binary Checksum Concept Simulator",
                 font=("Arial", 16, "bold"), bg="#f4f4f4").pack(pady=(18, 20))

        self.data_entry = self.add_entry("Enter Binary Data (only 0 and 1):", "10110010 01011100")
        self.checksum_entry = self.add_entry("Enter Checksum Bits (8 bits):", "")

        buttons = tk.Frame(root, bg="#f4f4f4")
        buttons.pack(pady=18)
        self.make_button(buttons, "محاسبه", self.calculate).pack(side="left", padx=7)
        self.make_button(buttons, "بررسی", self.verify).pack(side="left", padx=7)
        self.make_button(buttons, "تولید", self.generate).pack(side="left", padx=7)
        self.make_button(buttons, "پاکسازی", self.clear).pack(side="left", padx=7)

        self.activity = tk.Label(root, text="Live Activity: Ready for binary input (0 and 1).",
                                 font=("Arial", 10), fg="#283c9b", bg="#f4f4f4", anchor="w")
        self.activity.pack(fill="x", padx=30, pady=(8, 15))

        self.result = tk.Label(root, text="Checksum (binary): -",
                               font=("Arial", 13, "bold"), bg="#f4f4f4", anchor="w")
        self.result.pack(fill="x", padx=30, pady=5)

        self.status = tk.Label(root, text="وضعیت: منتظر بررسی",
                               font=("Arial", 12, "bold"), bg="#f4f4f4", anchor="w")
        self.status.pack(fill="x", padx=30, pady=12)

        tk.Label(root, text="روش محاسبه: جمع ۸ بیتی با مکمل یک (One's Complement)",
                 font=("Arial", 9), fg="#555", bg="#f4f4f4").pack(side="bottom", pady=15)

    def add_entry(self, label, default):
        tk.Label(self.root, text=label, font=("Arial", 11), bg="#f4f4f4",
                 anchor="w").pack(fill="x", padx=30)
        entry = tk.Entry(self.root, font=("Consolas", 13), width=58)
        entry.pack(padx=30, pady=(5, 14), ipady=5)
        entry.insert(0, default)
        return entry

    def make_button(self, parent, text, command):
        return tk.Button(parent, text=text, command=command, width=11,
                         font=("Arial", 10, "bold"), relief="raised", cursor="hand2")

    def get_data(self):
        data = clean_bits(self.data_entry.get())
        if not valid_binary(data):
            raise ValueError("داده باید فقط شامل 0 و 1 باشد.")
        return data

    def calculate(self):
        try:
            data = self.get_data()
            value = ones_complement_checksum(data)
            self.checksum_entry.delete(0, tk.END)
            self.checksum_entry.insert(0, value)
            self.result.config(text=f"Checksum (binary): {value}")
            self.activity.config(text="Live Activity: Checksum calculated successfully.")
            self.status.config(text="وضعیت: چک‌سام با موفقیت محاسبه شد", fg="green")
        except ValueError as error:
            messagebox.showerror("Input Error", str(error))

    def generate(self):
        # Generate the checksum for the currently entered data.
        self.calculate()
        if self.checksum_entry.get():
            self.activity.config(text="Live Activity: Checksum generated and placed in its field.")

    def verify(self):
        try:
            data = self.get_data()
            checksum = clean_bits(self.checksum_entry.get())
            if not valid_binary(checksum) or len(checksum) != 8:
                raise ValueError("چک‌سام باید دقیقاً ۸ بیت و فقط شامل 0 و 1 باشد.")
            ok = verify_checksum(data, checksum)
            self.result.config(text=f"Checksum (binary): {checksum}")
            if ok:
                self.activity.config(text="Live Activity: Verification successful; no error detected.")
                self.status.config(text="وضعیت: داده معتبر است؛ خطایی تشخیص داده نشد", fg="green")
            else:
                self.activity.config(text="Live Activity: Verification failed; data may contain an error.")
                self.status.config(text="وضعیت: داده نامعتبر است؛ احتمال خطا وجود دارد", fg="red")
        except ValueError as error:
            messagebox.showerror("Input Error", str(error))

    def clear(self):
        self.data_entry.delete(0, tk.END)
        self.checksum_entry.delete(0, tk.END)
        self.result.config(text="Checksum (binary): -")
        self.activity.config(text="Live Activity: Ready for binary input (0 and 1).")
        self.status.config(text="وضعیت: منتظر بررسی", fg="black")

if __name__ == "__main__":
    root = tk.Tk()
    app = ChecksumApp(root)
    root.mainloop()
