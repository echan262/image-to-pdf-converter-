import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image
from fpdf import FPDF
from PyPDF2 import PdfMerger
import subprocess
import os
import shutil
import threading

file_paths = []  # Original files
processed_files = []  # Processed files
file_vars = []  # For original files
processed_vars = []  # For processed files
orientation = "P"
paper_size = "A4"

# Dark mode color scheme
DARK_BG = "#2c3e50"
DARK_FG = "#ecf0f1"
DARK_SECONDARY = "#34495e"
ACCENT_COLOR = "#3498db"
SUCCESS_COLOR = "#2ecc71"
WARNING_COLOR = "#f39c12"
ERROR_COLOR = "#e74c3c"

def add_file():
    paths = filedialog.askopenfilenames(
        filetypes=[("Images & PDFs", "*.jpg *.jpeg *.png *.bmp *.pdf")],
        title="Select Files to Add"
    )
    if paths:
        file_paths.extend(paths)
        update_file_lists()
        show_status(f"Added {len(paths)} file(s)", "info")

def update_file_lists():
    # Clear both lists
    for widget in original_files_frame.winfo_children():
        widget.destroy()
    for widget in processed_files_frame.winfo_children():
        widget.destroy()
    
    file_vars.clear()
    processed_vars.clear()
    
    # Original files section
    if not file_paths:
        empty_label = tk.Label(
            original_files_frame,
            text="No original files added yet",
            bg=DARK_BG,
            fg=DARK_FG,
            font=("Segoe UI", 9, "italic")
        )
        empty_label.pack(pady=10)
    else:
        for path in file_paths:
            var = tk.BooleanVar(value=False)
            frame = tk.Frame(original_files_frame, bg=DARK_BG, padx=5, pady=2)
            frame.pack(anchor="w", fill="x", pady=1)
            
            cb = tk.Checkbutton(
                frame,
                variable=var,
                bg=DARK_BG,
                activebackground=DARK_BG,
                selectcolor=DARK_SECONDARY,
                bd=0
            )
            cb.pack(side="left", padx=(0, 5))
            
            file_icon = "📄" if path.lower().endswith('.pdf') else "🖼️"
            label = tk.Label(
                frame,
                text=f"{file_icon} {os.path.basename(path)}",
                bg=DARK_BG,
                fg=DARK_FG,
                anchor="w",
                font=("Segoe UI", 9)
            )
            label.pack(side="left", fill="x", expand=True)
            
            file_vars.append(var)
    
    # Processed files section
    if not processed_files:
        empty_label = tk.Label(
            processed_files_frame,
            text="No processed files yet",
            bg=DARK_BG,
            fg=DARK_FG,
            font=("Segoe UI", 9, "italic")
        )
        empty_label.pack(pady=10)
    else:
        for path in processed_files:
            var = tk.BooleanVar(value=False)
            frame = tk.Frame(processed_files_frame, bg=DARK_BG, padx=5, pady=2)
            frame.pack(anchor="w", fill="x", pady=1)
            
            cb = tk.Checkbutton(
                frame,
                variable=var,
                bg=DARK_BG,
                activebackground=DARK_BG,
                selectcolor=DARK_SECONDARY,
                bd=0
            )
            cb.pack(side="left", padx=(0, 5))
            
            file_icon = "📄" if path.lower().endswith('.pdf') else "🖼️"
            label = tk.Label(
                frame,
                text=f"{file_icon} {os.path.basename(path)}",
                bg=DARK_BG,
                fg=DARK_FG,
                anchor="w",
                font=("Segoe UI", 9)
            )
            label.pack(side="left", fill="x", expand=True)
            
            # Add save as button for processed files
            save_btn = ttk.Button(
                frame,
                text="Save",
                command=lambda p=path: save_file_as(p),
                width=6,
                style="Small.TButton"
            )
            save_btn.pack(side="right", padx=(5, 0))
            
            processed_vars.append(var)

def select_all_original():
    for var in file_vars:
        var.set(True)

def select_all_processed():
    for var in processed_vars:
        var.set(True)

def save_file_as(file_path):
    if file_path.lower().endswith('.pdf'):
        default_ext = ".pdf"
        filetypes = [("PDF Files", "*.pdf")]
    else:
        default_ext = ".png"
        filetypes = [("Image Files", "*.png *.jpg *.jpeg *.bmp")]
    
    save_path = filedialog.asksaveasfilename(
        defaultextension=default_ext,
        filetypes=filetypes,
        initialfile=os.path.basename(file_path),
        title="Save File As"
    )
    
    if save_path:
        try:
            shutil.copyfile(file_path, save_path)
            show_status(f"File saved as: {os.path.basename(save_path)}", "success")
        except Exception as e:
            show_status(f"Error saving file: {str(e)}", "error")

def remove_selected_files():
    global file_paths, processed_files
    
    # Remove selected original files
    new_files = []
    removed_count = 0
    for path, var in zip(file_paths, file_vars):
        if not var.get():
            new_files.append(path)
        else:
            removed_count += 1
    file_paths[:] = new_files
    
    # Remove selected processed files
    new_processed = []
    for path, var in zip(processed_files, processed_vars):
        if not var.get():
            new_processed.append(path)
        else:
            removed_count += 1
    processed_files[:] = new_processed
    
    if removed_count == 0:
        show_status("Please select files to remove by checking the boxes", "warning")
        return
        
    update_file_lists()
    
    if removed_count == 1:
        show_status("1 file was removed", "info")
    else:
        show_status(f"{removed_count} files were removed", "info")

def show_status(message, msg_type="info"):
    status_label.config(text=message)
    if msg_type == "info":
        status_label.config(foreground=DARK_FG)
    elif msg_type == "success":
        status_label.config(foreground=SUCCESS_COLOR)
    elif msg_type == "warning":
        status_label.config(foreground=WARNING_COLOR)
    elif msg_type == "error":
        status_label.config(foreground=ERROR_COLOR)
    
    root.after(5000, lambda: status_label.config(text="Ready", foreground=DARK_FG))

def convert_images_to_pdf():
    images = [f for f in file_paths if f.lower().endswith((".png", ".jpg", ".jpeg", ".bmp"))]
    if not images:
        show_status("No images selected", "warning")
        return
        
    out_path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF Files", "*.pdf")],
        title="Save PDF As"
    )
    if not out_path:
        return
        
    sizes = {"A4": (210, 297), "Letter": (216, 279), "Legal": (216, 356)}
    width_mm, height_mm = sizes.get(paper_size, (210, 297))
    pdf = FPDF(orientation, "mm", (width_mm, height_mm))
    
    try:
        show_status("Converting images to PDF...")
        for img_path in images:
            img = Image.open(img_path)
            if img.mode != 'RGB':
                img = img.convert("RGB")
            img_width, img_height = img.size
            scale = min(width_mm / img_width, height_mm / img_height)
            new_w = img_width * scale
            new_h = img_height * scale
            pdf.add_page()
            pdf.image(img_path, x=(width_mm - new_w) / 2, y=(height_mm - new_h) / 2, w=new_w, h=new_h)
            
        pdf.output(out_path)
        processed_files.append(out_path)
        update_file_lists()
        show_status(f"PDF created: {os.path.basename(out_path)}", "success")
    except Exception as e:
        show_status(f"Error: {str(e)}", "error")

def merge_pdfs():
    pdfs = [f for f in file_paths if f.lower().endswith('.pdf')]
    if not pdfs:
        show_status("No PDFs selected", "warning")
        return
        
    out_path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF Files", "*.pdf")],
        title="Save Merged PDF As"
    )
    if not out_path:
        return
        
    merger = PdfMerger()
    try:
        show_status("Merging PDFs...")
        for path in pdfs:
            merger.append(path)
            
        merger.write(out_path)
        merger.close()
        processed_files.append(out_path)
        update_file_lists()
        show_status(f"PDFs merged: {os.path.basename(out_path)}", "success")
    except Exception as e:
        show_status(f"Error: {str(e)}", "error")

def compress_pdf():
    pdfs = [f for f in file_paths if f.lower().endswith('.pdf')]
    if not pdfs:
        show_status("No PDFs to compress", "warning")
        return
        
    if len(pdfs) > 1:
        index = select_pdf_dialog(pdfs)
        if index is None:
            return
        pdf_to_compress = pdfs[index]
    else:
        pdf_to_compress = pdfs[0]
        
    default_name = os.path.splitext(os.path.basename(pdf_to_compress))[0] + "_compressed.pdf"
    save_path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        initialfile=default_name,
        filetypes=[("PDF Files", "*.pdf")],
        title="Save Compressed PDF As"
    )
    if not save_path:
        return
        
    gs = shutil.which("gswin64c") or shutil.which("gswin32c") or shutil.which("gs")
    if not gs:
        show_status("Ghostscript not found in system PATH", "error")
        return
        
    cmd = [
        gs, "-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.4", "-dPDFSETTINGS=/ebook",
        "-dNOPAUSE", "-dQUIET", "-dBATCH",
        f"-sOutputFile={save_path}", pdf_to_compress
    ]
    
    try:
        show_status("Compressing PDF (this may take a while)...")
        
        def run_compression():
            try:
                subprocess.run(cmd, check=True)
                processed_files.append(save_path)
                root.after(0, update_file_lists)
                root.after(0, lambda: show_status(f"PDF compressed: {os.path.basename(save_path)}", "success"))
            except subprocess.CalledProcessError as e:
                root.after(0, lambda: show_status(f"Compression failed: {str(e)}", "error"))
        
        threading.Thread(target=run_compression, daemon=True).start()
    except Exception as e:
        show_status(f"Error: {str(e)}", "error")

def select_pdf_dialog(pdf_list):
    dialog = tk.Toplevel(root)
    dialog.title("Select PDF")
    dialog.geometry("400x300")
    dialog.resizable(False, False)
    dialog.transient(root)
    dialog.grab_set()
    dialog.configure(bg=DARK_BG)
    
    label = tk.Label(
        dialog,
        text="Choose PDF to compress:",
        bg=DARK_BG,
        fg=DARK_FG,
        font=("Segoe UI", 10)
    )
    label.pack(pady=10)
    
    frame = tk.Frame(dialog, bg=DARK_BG)
    frame.pack(fill="both", expand=True, padx=10)
    
    scrollbar = ttk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")
    
    lb = tk.Listbox(
        frame,
        yscrollcommand=scrollbar.set,
        bg=DARK_BG,
        fg=DARK_FG,
        selectbackground=ACCENT_COLOR,
        selectforeground="white",
        font=("Segoe UI", 10),
        relief="flat",
        highlightthickness=0
    )
    
    for pdf in pdf_list:
        lb.insert(tk.END, os.path.basename(pdf))
    lb.pack(side="left", fill="both", expand=True)
    
    scrollbar.config(command=lb.yview)
    
    result = {"index": None}
    
    def confirm():
        sel = lb.curselection()
        if sel:
            result["index"] = sel[0]
            dialog.destroy()
        else:
            messagebox.showwarning("No selection", "Please select one PDF.")
    
    btn_frame = tk.Frame(dialog, bg=DARK_BG)
    btn_frame.pack(pady=10)
    
    ttk.Button(
        btn_frame,
        text="Cancel",
        command=dialog.destroy
    ).pack(side="left", padx=5)
    
    ttk.Button(
        btn_frame,
        text="OK",
        command=confirm,
        style="Accent.TButton"
    ).pack(side="left", padx=5)
    
    dialog.wait_window()
    return result["index"]

def create_gui():
    global root, original_files_frame, processed_files_frame, status_label
    
    root = tk.Tk()
    root.title("PDF Tool")
    root.geometry("550x650")
    root.resizable(False, False)
    root.configure(bg=DARK_BG)
    
    # Custom styles
    style = ttk.Style()
    style.theme_use('clam')
    
    # Configure dark mode styles
    style.configure('.', background=DARK_BG, foreground=DARK_FG)
    style.configure('TButton', background=DARK_SECONDARY, foreground=DARK_FG, 
                   borderwidth=1, focusthickness=3, focuscolor='none')
    style.map('TButton', background=[('active', ACCENT_COLOR)])
    style.configure('Accent.TButton', background=ACCENT_COLOR, foreground='white')
    style.map('Accent.TButton', background=[('active', '#2980b9')])
    style.configure('Small.TButton', background=DARK_SECONDARY, foreground=DARK_FG, font=("Segoe UI", 8))
    style.configure('TFrame', background=DARK_BG)
    style.configure('TLabel', background=DARK_BG, foreground=DARK_FG)
    style.configure('TCombobox', fieldbackground=DARK_SECONDARY, foreground=DARK_FG)
    style.configure('TRadiobutton', background=DARK_BG, foreground=DARK_FG)
    
    # Header
    header_frame = tk.Frame(root, bg=ACCENT_COLOR)
    header_frame.pack(fill="x", padx=0, pady=0)
    
    title = tk.Label(
        header_frame,
        text="PDF Tool v3.5",
        font=("Segoe UI", 18, "bold"),
        bg=ACCENT_COLOR,
        fg="white",
        padx=20,
        pady=10
    )
    title.pack(side="left")
    
    creator_label = tk.Label(
        header_frame,
        text="BY.Echan Hardinata",
        font=("Segoe UI", 9),
        bg=ACCENT_COLOR,
        fg="white"
    )
    creator_label.pack(side="right", padx=20)
    
    # Main content frame
    main_frame = tk.Frame(root, bg=DARK_BG)
    main_frame.pack(fill="both", expand=True, padx=20, pady=10)
    
    # Original files section
    original_files_lf = tk.LabelFrame(
        main_frame,
        text="Original Files",
        bg=DARK_BG,
        fg=DARK_FG,
        font=("Segoe UI", 10, "bold"),
        padx=10,
        pady=10
    )
    original_files_lf.pack(fill="x", pady=(0, 10))
    
    # Button group for add/remove/select all
    btn_group = tk.Frame(original_files_lf, bg=DARK_BG)
    btn_group.pack(fill="x", pady=5)
    
    ttk.Button(
        btn_group,
        text="Add Files",
        command=add_file,
        style="Small.TButton"
    ).pack(side="left", padx=(0, 5), fill="x", expand=True)
    
    ttk.Button(
        btn_group,
        text="Remove",
        command=remove_selected_files,
        width=8,
        style="Small.TButton"
    ).pack(side="left", padx=5)
    
    ttk.Button(
        btn_group,
        text="Select All",
        command=select_all_original,
        width=8,
        style="Small.TButton"
    ).pack(side="left", padx=(0, 5))
    
    # Original files list frame with scrollbar
    original_list_container = tk.Frame(original_files_lf, bg=DARK_BG, height=80)
    original_list_container.pack_propagate(False)
    original_list_container.pack(fill="both", expand=True)
    
    original_canvas = tk.Canvas(original_list_container, bg=DARK_BG, highlightthickness=0)
    original_scrollbar = ttk.Scrollbar(original_list_container, orient="vertical", command=original_canvas.yview)
    original_files_frame = tk.Frame(original_canvas, bg=DARK_BG)
    
    original_files_frame.bind(
        "<Configure>",
        lambda e: original_canvas.configure(
            scrollregion=original_canvas.bbox("all")
        )
    )
    
    original_canvas.create_window((0, 0), window=original_files_frame, anchor="nw")
    original_canvas.configure(yscrollcommand=original_scrollbar.set)
    
    original_scrollbar.pack(side="right", fill="y")
    original_canvas.pack(side="left", fill="both", expand=True)
    
    # Processed files section
    processed_files_lf = tk.LabelFrame(
        main_frame,
        text="Processed Files",
        bg=DARK_BG,
        fg=DARK_FG,
        font=("Segoe UI", 10, "bold"),
        padx=10,
        pady=10
    )
    processed_files_lf.pack(fill="x", pady=(0, 10))
    
    # Button group for select all (processed files)
    processed_btn_group = tk.Frame(processed_files_lf, bg=DARK_BG)
    processed_btn_group.pack(fill="x", pady=5)
    
    ttk.Button(
        processed_btn_group,
        text="Select All",
        command=select_all_processed,
        width=8,
        style="Small.TButton"
    ).pack(side="left", padx=(0, 5))
    
    # Processed files list frame with scrollbar
    processed_list_container = tk.Frame(processed_files_lf, bg=DARK_BG, height=60)
    processed_list_container.pack_propagate(False)
    processed_list_container.pack(fill="both", expand=True)
    
    processed_canvas = tk.Canvas(processed_list_container, bg=DARK_BG, highlightthickness=0)
    processed_scrollbar = ttk.Scrollbar(processed_list_container, orient="vertical", command=processed_canvas.yview)
    processed_files_frame = tk.Frame(processed_canvas, bg=DARK_BG)
    
    processed_files_frame.bind(
        "<Configure>",
        lambda e: processed_canvas.configure(
            scrollregion=processed_canvas.bbox("all")
        )
    )
    
    processed_canvas.create_window((0, 0), window=processed_files_frame, anchor="nw")
    processed_canvas.configure(yscrollcommand=processed_scrollbar.set)
    
    processed_scrollbar.pack(side="right", fill="y")
    processed_canvas.pack(side="left", fill="both", expand=True)
    
    # Operations section - Modified to have smaller side-by-side buttons
    ops_frame = tk.LabelFrame(
        main_frame,
        text="PDF Operations",
        bg=DARK_BG,
        fg=DARK_FG,
        font=("Segoe UI", 10, "bold"),
        padx=10,
        pady=10
    )
    ops_frame.pack(fill="x", pady=(0, 10))
    
    # Create a frame for the operation buttons
    ops_btn_frame = tk.Frame(ops_frame, bg=DARK_BG)
    ops_btn_frame.pack(fill="x", pady=5)
    
    # Smaller operation buttons arranged horizontally
    ttk.Button(
        ops_btn_frame,
        text="Convert",
        command=lambda: threading.Thread(target=convert_images_to_pdf, daemon=True).start(),
        style="Small.TButton",
        width=10
    ).pack(side="left", padx=2, fill="x", expand=True)
    
    ttk.Button(
        ops_btn_frame,
        text="Merge",
        command=lambda: threading.Thread(target=merge_pdfs, daemon=True).start(),
        style="Small.TButton",
        width=10
    ).pack(side="left", padx=2, fill="x", expand=True)
    
    ttk.Button(
        ops_btn_frame,
        text="Compress",
        command=lambda: threading.Thread(target=compress_pdf, daemon=True).start(),
        style="Small.TButton",
        width=10
    ).pack(side="left", padx=2, fill="x", expand=True)
    
    # Settings section with integrated status
    settings_frame = tk.LabelFrame(
        main_frame,
        text="Settings",
        bg=DARK_BG,
        fg=DARK_FG,
        font=("Segoe UI", 10, "bold"),
        padx=10,
        pady=10
    )
    settings_frame.pack(fill="x", pady=(0, 10))

    # Create a container frame for settings options
    settings_container = tk.Frame(settings_frame, bg=DARK_BG)
    settings_container.pack(fill="x")

    # Orientation frame (left side)
    orient_frame = tk.Frame(settings_container, bg=DARK_BG)
    orient_frame.pack(side="left", padx=10, fill="x", expand=True)

    ttk.Label(
        orient_frame,
        text="Orientation:",
        font=("Segoe UI", 9)
    ).pack(anchor="w")

    orient_var = tk.StringVar(value=orientation)
    ttk.Radiobutton(
        orient_frame,
        text="Portrait",
        variable=orient_var,
        value="P",
        command=lambda: set_orientation(orient_var.get())
    ).pack(anchor="w", pady=2)

    ttk.Radiobutton(
        orient_frame,
        text="Landscape",
        variable=orient_var,
        value="L",
        command=lambda: set_orientation(orient_var.get())
    ).pack(anchor="w", pady=2)

    # Paper size frame (right side)
    paper_frame = tk.Frame(settings_container, bg=DARK_BG)
    paper_frame.pack(side="left", padx=10, fill="x", expand=True)

    ttk.Label(
        paper_frame,
        text="Paper Size:",
        font=("Segoe UI", 9)
    ).pack(anchor="w")

    paper_var = tk.StringVar(value=paper_size)
    paper_menu = ttk.Combobox(
        paper_frame,
        textvariable=paper_var,
        values=["A4", "Letter", "Legal"],
        state="readonly",
        font=("Segoe UI", 9)
    )
    paper_menu.pack(fill="x", pady=5)
    paper_menu.bind("<<ComboboxSelected>>", lambda e: set_paper_size(paper_var.get()))

    # Status label at the bottom center of settings frame
    status_frame = tk.Frame(bg=DARK_BG)
    status_frame.pack(fill="y", pady=(0,45))
    
    status_label = ttk.Label(
        status_frame,
        text="Ready",
        font=("Segoe UI", 13),
        foreground=DARK_FG,
        anchor="center"
    )
    status_label.pack(fill="x")
    
    # Initialize file lists
    update_file_lists()
    
    root.mainloop()

def set_orientation(value):
    global orientation
    orientation = value

def set_paper_size(value):
    global paper_size
    paper_size = value

if __name__ == "__main__":
    create_gui()