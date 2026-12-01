import tkinter as tk
from tkinter import messagebox

def clean_bits(value):
    return "".join(value.split())

def valid_binary(value):
    return bool(value) and all(ch in "01" for ch in value)

def crc_remainder(data, generator):
    """Modulo-2 binary division; XOR is used instead of subtraction."""
    work = list(data + "0" * (len(generator) - 1))
    divisor = list(generator)

    for i in range(len(data)):
        if work[i] == "1":
            for j in range(len(divisor)):
                work[i + j] = str(int(work[i + j] != divisor[j]))

    return "".join(work[-(len(generator) - 1):]) if len(generator) > 1 else ""

def divide_remainder(frame, generator):
    """Return remainder when a received frame is divided by generator."""
    work = list(frame)
    divisor = list(generator)

    for i in range(len(frame) - len(generator) + 1):
        if work[i] == "1":
            for j in range(len(divisor)):
                work[i + j] = str(int(work[i + j] != divisor[j]))

    return "".join(work[-(len(generator) - 1):]) if len(generator) > 1 else ""

class CRCApp:
    def __init__(self, root):
        self.root = root
        root.title("CRC Concept")
        root.geometry("760x570")
        root.resizable(False, False)
        root.configure(bg="#f4f4f4")

        tk.Label(root, text="CRC Concept", font=("Arial", 16, "bold"),
                 bg="#f4f4f4").pack(pady=(18, 22))

        self.data_entry = self.add_entry("Data (0 and 1):", "1101011011")
        self.generator_entry = self.add_entry("Generator (0 and 1):", "10011")

        buttons = tk.Frame(root, bg="#f4f4f4")
        buttons.pack(pady=16)
        self.make_button(buttons, "محاسبه", self.calculate).pack(side="left", padx=7)
        self.make_button(buttons, "بررسی", self.verify).pack(side="left", padx=7)
        self.make_button(buttons, "تولید", self.generate).pack(side="left", padx=7)
        self.make_button(buttons, "پاکسازی", self.clear).pack(side="left", padx=7)

        self.activity = tk.Label(root, text="Live: waiting for 0 and 1...",
                                 font=("Arial", 10), fg="#283c9b",
                                 bg="#f4f4f4", anchor="w")
        self.activity.pack(fill="x", padx=30, pady=(12, 14))

        self.crc_result = tk.Label(root, text="CRC: -", font=("Arial", 13, "bold"),
                                   bg="#f4f4f4", anchor="w")
        self.crc_result.pack(fill="x", padx=30, pady=5)

        tk.Label(root, text="Generated frame (Data + CRC):",
                 font=("Arial", 10), bg="#f4f4f4", anchor="w").pack(fill="x", padx=30, pady=(15, 3))
        self.frame_entry = tk.Entry(root, font=("Consolas", 12), width=78)
        self.frame_entry.pack(padx=30, ipady=5)

        self.status = tk.Label(root, text="وضعیت: منتظر بررسی",
                               font=("Arial", 12, "bold"), bg="#f4f4f4", anchor="w")
        self.status.pack(fill="x", padx=30, pady=16)

        tk.Label(root, text="در بررسی، باقی‌مانده تقسیم فریم بر Generator باید صفر باشد.",
                 font=("Arial", 9), fg="#555", bg="#f4f4f4").pack(side="bottom", pady=14)

    def add_entry(self, label, default):
        tk.Label(self.root, text=label, font=("Arial", 11), bg="#f4f4f4",
                 anchor="w").pack(fill="x", padx=30)
        entry = tk.Entry(self.root, font=("Consolas", 13), width=65)
        entry.pack(padx=30, pady=(5, 15), ipady=5)
        entry.insert(0, default)
        return entry

    def make_button(self, parent, text, command):
        return tk.Button(parent, text=text, command=command, width=11,
                         font=("Arial", 10, "bold"), relief="raised", cursor="hand2")

    def get_inputs(self):
        data = clean_bits(self.data_entry.get())
        generator = clean_bits(self.generator_entry.get())
        if not valid_binary(data):
            raise ValueError("Data باید فقط شامل 0 و 1 باشد.")
        if not valid_binary(generator) or len(generator) < 2:
            raise ValueError("Generator باید حداقل دو بیت و فقط شامل 0 و 1 باشد.")
        if generator[0] != "1":
            raise ValueError("بیت اول Generator باید 1 باشد.")
        if generator[-1] != "1":
            raise ValueError("برای این شبیه‌ساز، بیت آخر Generator نیز باید 1 باشد.")
        return data, generator

    def calculate(self):
        try:
            data, generator = self.get_inputs()
            remainder = crc_remainder(data, generator)
            self.crc_result.config(text=f"CRC: {remainder}")
            self.activity.config(text="Live: CRC remainder calculated successfully.")
            self.status.config(text="وضعیت: محاسبه با موفقیت انجام شد", fg="green")
            return data, generator, remainder
        except ValueError as error:
            messagebox.showerror("Input Error", str(error))
            return None

    def generate(self):
        result = self.calculate()
        if result:
            data, generator, remainder = result
            frame = data + remainder
            self.frame_entry.delete(0, tk.END)
            self.frame_entry.insert(0, frame)
            self.activity.config(text="Live: Transmitted frame generated (Data + CRC).")
            self.status.config(text="وضعیت: فریم ارسالی تولید شد", fg="green")

    def verify(self):
        try:
            _, generator = self.get_inputs()
            frame = clean_bits(self.frame_entry.get())
            if not valid_binary(frame):
                raise ValueError("فریم جهت بررسی باید فقط شامل 0 و 1 باشد.")
            if len(frame) < len(generator):
                raise ValueError("طول فریم باید حداقل به اندازه Generator باشد.")

            remainder = divide_remainder(frame, generator)
            self.activity.config(text=f"Live: Verification remainder = {remainder}")
            if all(bit == "0" for bit in remainder):
                self.status.config(text="وضعیت: فریم معتبر است؛ خطایی تشخیص داده نشد", fg="green")
            else:
                self.status.config(text="وضعیت: فریم نامعتبر است؛ احتمال خطا وجود دارد", fg="red")
        except ValueError as error:
            messagebox.showerror("Input Error", str(error))

    def clear(self):
        self.data_entry.delete(0, tk.END)
        self.generator_entry.delete(0, tk.END)
        self.frame_entry.delete(0, tk.END)
        self.crc_result.config(text="CRC: -")
        self.activity.config(text="Live: waiting for 0 and 1...")
        self.status.config(text="وضعیت: منتظر بررسی", fg="black")

if __name__ == "__main__":
    root = tk.Tk()
    app = CRCApp(root)
    root.mainloop()
