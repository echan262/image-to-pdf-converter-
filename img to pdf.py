import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
from fpdf import FPDF

file_paths = []

def add_files():
    global file_paths
    new_files = filedialog.askopenfilenames(title="Pilih Gambar",
                                            filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.bmp")])
    if new_files:
        if len(file_paths) + len(new_files) > 10:
            messagebox.showwarning("Peringatan", "Maksimal hanya bisa memilih 10 gambar!")
            return
        file_paths.extend(new_files)
        update_file_list()

def update_file_list():
    file_listbox.delete(0, tk.END)
    for file in file_paths:
        file_listbox.insert(tk.END, file.split("/")[-1])

def remove_file():
    global file_paths
    selection = file_listbox.curselection()
    if not selection:
        messagebox.showinfo("Info", "Pilih file yang ingin dihapus.")
        return
    index = selection[0]
    del file_paths[index]
    update_file_list()

def convert_to_pdf():
    if not file_paths:
        messagebox.showwarning("Peringatan", "Harap tambahkan gambar terlebih dahulu!")
        return

    orientation = orientation_var.get()
    paper_size = paper_var.get()

    paper_sizes = {
        "A4": (210, 297),
        "Letter": (216, 279),
        "Legal": (216, 356)
    }

    pdf_width, pdf_height = paper_sizes[paper_size]
    pdf = FPDF(orientation, 'mm', (pdf_width, pdf_height))

    try:
        for file_path in file_paths:
            image = Image.open(file_path)
            if image.mode != 'RGB':
                image = image.convert('RGB')
            width, height = image.size
            scale = min(pdf_width / width, pdf_height / height)
            new_width, new_height = width * scale, height * scale
            pdf.add_page()
            pdf.image(file_path, x=(pdf_width - new_width) / 2, y=(pdf_height - new_height) / 2,
                      w=new_width, h=new_height)

        pdf_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])
        if not pdf_path:
            return

        pdf.output(pdf_path)
        messagebox.showinfo("Sukses", f"Gambar telah berhasil dikonversi ke PDF!\nDisimpan di: {pdf_path}")
    except Exception as e:
        messagebox.showerror("Error", f"Terjadi kesalahan: {e}")

def set_orientation(mode):
    orientation_var.set(mode)
    if mode == "P":
        portrait_button.config(bg="#1ABC9C", fg="white")
        landscape_button.config(bg="#ABB2B9", fg="black")
    else:
        landscape_button.config(bg="#1ABC9C", fg="white")
        portrait_button.config(bg="#ABB2B9", fg="black")

def create_gui():
    global file_listbox, orientation_var, paper_var, portrait_button, landscape_button

    root = tk.Tk()
    root.title("Konversi Gambar ke PDF")
    root.geometry("450x500")
    root.configure(bg="#2E4053")

    title_label = tk.Label(root, text="Konversi Gambar ke PDF", font=("Arial", 16, "bold"),
                           fg="white", bg="#2E4053")
    title_label.pack(pady=(10, 0))

    info_label = tk.Label(root,
                          text="Format yang didukung: PNG, JPG, JPEG, BMP",
                          font=("Arial", 9), fg="lightgray", bg="#2E4053")
    info_label.pack(pady=(0, 10))

    add_file_button = tk.Button(root, text="Add File", font=("Arial", 12), bg="#1ABC9C", fg="white",
                                command=add_files, padx=10, pady=5)
    add_file_button.pack(pady=5)

    file_listbox = tk.Listbox(root, width=50, height=7, bg="#F0F3F4", font=("Arial", 10))
    file_listbox.pack(pady=5)

    remove_button = tk.Button(root, text="Hapus File", font=("Arial", 10), bg="#E67E22", fg="white",
                              command=remove_file)
    remove_button.pack(pady=5)

    frame_orientasi = tk.Frame(root, bg="#F0F3F4")
    frame_orientasi.pack(pady=5)

    orientation_label = tk.Label(frame_orientasi, text="Orientasi:", font=("Arial", 12))
    orientation_label.pack(side="left", padx=5)

    orientation_var = tk.StringVar(value="P")
    portrait_button = tk.Button(frame_orientasi, text="Tegak", width=8, font=("Arial", 10),
                                bg="#1ABC9C", fg="white", command=lambda: set_orientation("P"))
    landscape_button = tk.Button(frame_orientasi, text="Tidur", width=8, font=("Arial", 10),
                                 bg="#ABB2B9", fg="black", command=lambda: set_orientation("L"))
    portrait_button.pack(side="left", padx=5)
    landscape_button.pack(side="left", padx=5)

    frame_paper = tk.Frame(root, bg="#F0F3F4")
    frame_paper.pack(pady=5)

    paper_label = tk.Label(frame_paper, text="Ukuran Kertas:", font=("Arial", 12))
    paper_label.pack(side="left", padx=5)

    paper_var = tk.StringVar(value="A4")
    paper_dropdown = tk.OptionMenu(frame_paper, paper_var, "A4", "Letter", "Legal")
    paper_dropdown.pack(side="left", padx=5)

    bottom_frame = tk.Frame(root, bg="#2E4053")
    bottom_frame.pack(side="bottom", fill="x", pady=5)

    convert_button = tk.Button(bottom_frame, text="Convert", font=("Arial", 12, "bold"),
                               bg="#E74C3C", fg="white", command=convert_to_pdf, padx=10, pady=5)
    convert_button.pack(side="top", pady=(5, 0))

    creator_label = tk.Label(bottom_frame, text="BY M.Echan Hardinata", font=("Arial", 9),
                             fg="white", bg="#2E4053", anchor="w")
    creator_label.pack(side="left", padx=10, pady=(5, 8))

    root.mainloop()

if __name__ == "__main__":
    create_gui()