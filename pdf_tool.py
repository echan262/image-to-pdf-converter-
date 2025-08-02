import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk, ImageDraw, ImageFont
from fpdf import FPDF
from PyPDF2 import PdfMerger, PdfReader, PdfWriter
import subprocess
import os
import shutil
import threading
import fitz  # PyMuPDF
import io
import tempfile
import logging
import glob
from datetime import datetime

# Configure logging
logging.basicConfig(
    filename='pdf_tool.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Global variables
file_paths = []
processed_files = []
file_vars = []
processed_vars = []
orientation = "P"
paper_size = "A4"
recent_files = []
MAX_RECENT_FILES = 10

DARK_BG = "#2c3e50"
DARK_FG = "#D3D3D3"
DARK_SECONDARY = "#34495e"
ACCENT_COLOR = "#3498db"
SUCCESS_COLOR = "#2ecc71"
WARNING_COLOR = "#f39c12"
ERROR_COLOR = "#e74c3c"
COLOUR_RANDOM = "#FE9900"

def load_recent_files():
    global recent_files
    try:
        if os.path.exists('recent_files.txt'):
            with open('recent_files.txt', 'r') as f:
                recent_files = [line.strip() for line in f.readlines() if os.path.exists(line.strip())]
    except Exception as e:
        logging.error(f"Error loading recent files: {str(e)}")
        recent_files = []

def save_recent_files():
    global recent_files
    try:
        with open('recent_files.txt', 'w') as f:
            for path in recent_files[:MAX_RECENT_FILES]:
                f.write(path + "\n")
    except Exception as e:
        logging.error(f"Error saving recent files: {str(e)}")

def add_to_recent_files(file_path):
    global recent_files
    if file_path in recent_files:
        recent_files.remove(file_path)
    recent_files.insert(0, file_path)
    if len(recent_files) > MAX_RECENT_FILES:
        recent_files = recent_files[:MAX_RECENT_FILES]
    save_recent_files()

def add_file():
    paths = filedialog.askopenfilenames(
        filetypes=[("Images & PDFs", "*.jpg *.jpeg *.png *.bmp *.pdf *.heic")],
        title="Select Files to Add"
    )
    if paths:
        valid_paths = validate_files(paths)
        file_paths.extend(valid_paths)
        for path in valid_paths:
            add_to_recent_files(path)
        update_file_lists()
        show_status(f"Added {len(valid_paths)} file(s)", "info")

def validate_files(file_list):
    valid_files = []
    for file in file_list:
        if not os.path.exists(file):
            show_status(f"File not found: {file}", "warning")
            continue
        if not file.lower().endswith((".png", ".jpg", ".jpeg", ".bmp", ".pdf", ".heic")):
            show_status(f"Unsupported file type: {file}", "warning")
            continue
        valid_files.append(file)
    return valid_files

def update_file_lists():
    for widget in original_files_frame.winfo_children():
        widget.destroy()
    for widget in processed_files_frame.winfo_children():
        widget.destroy()

    file_vars.clear()
    processed_vars.clear()

    if not file_paths:
        tk.Label(original_files_frame, text="No original files added yet", bg=DARK_BG, fg=DARK_FG, font=("Segoe UI", 9, "italic")).pack(pady=10)
    else:
        for path in file_paths:
            var = tk.BooleanVar(value=False)
            frame = tk.Frame(original_files_frame, bg=DARK_BG, padx=5, pady=2)
            frame.pack(anchor="w", fill="x", pady=1)

            cb = tk.Checkbutton(frame, variable=var, bg=DARK_BG, activebackground=DARK_BG, selectcolor=DARK_SECONDARY, bd=0)
            cb.pack(side="left", padx=(0, 5))

            file_icon = "📄" if path.lower().endswith('.pdf') else "🖼️"
            tk.Label(frame, text=f"{file_icon} {os.path.basename(path)}", bg=DARK_BG, fg=DARK_FG, anchor="w", font=("Segoe UI", 9)).pack(side="left", fill="x", expand=True)
            file_vars.append(var)

    if not processed_files:
        tk.Label(processed_files_frame, text="No processed files yet", bg=DARK_BG, fg=DARK_FG, font=("Segoe UI", 9, "italic")).pack(pady=10)
    else:
        for path in processed_files:
            var = tk.BooleanVar(value=False)
            frame = tk.Frame(processed_files_frame, bg=DARK_BG, padx=5, pady=2)
            frame.pack(anchor="w", fill="x", pady=1)

            cb = tk.Checkbutton(frame, variable=var, bg=DARK_BG, activebackground=DARK_BG, selectcolor=DARK_SECONDARY, bd=0)
            cb.pack(side="left", padx=(0, 5))

            file_icon = "📄" if path.lower().endswith('.pdf') else "🖼️"
            tk.Label(frame, text=f"{file_icon} {os.path.basename(path)}", bg=DARK_BG, fg=DARK_FG, anchor="w", font=("Segoe UI", 9)).pack(side="left", fill="x", expand=True)

            ttk.Button(frame, text="Save", command=lambda p=path: save_file_as(p), width=6, style="Small.TButton").pack(side="right", padx=(5, 0))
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
        filetypes = [("Image Files", "*.png *.jpg *.jpeg *.bmp *.heic")]

    save_path = filedialog.asksaveasfilename(
        defaultextension=default_ext,
        filetypes=filetypes,
        initialfile=os.path.basename(file_path),
        title="Save File As"
    )

    if save_path:
        try:
            shutil.copyfile(file_path, save_path)
            add_to_recent_files(save_path)
            show_status(f"File saved as: {os.path.basename(save_path)}", "success")
        except Exception as e:
            show_status(f"Error saving file: {str(e)}", "error")
            logging.error(f"Error saving file: {str(e)}")

def remove_selected_files():
    global file_paths, processed_files

    new_files = []
    removed_count = 0
    for path, var in zip(file_paths, file_vars):
        if not var.get():
            new_files.append(path)
        else:
            removed_count += 1
    file_paths[:] = new_files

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
    try:
        images = [f for f in file_paths if f.lower().endswith((".png", ".jpg", ".jpeg", ".bmp" ,".heic"))]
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

        # Create progress bar
        progress_window = tk.Toplevel(root)
        progress_window.title("Converting Images")
        progress_window.geometry("300x100")
        progress_window.resizable(False, False)

        tk.Label(progress_window, text="Converting images to PDF...").pack(pady=5)
        progress = ttk.Progressbar(progress_window, orient="horizontal", length=250, mode="determinate")
        progress.pack(pady=5)
        progress["maximum"] = len(images)

        try:
            for i, img_path in enumerate(images, 1):
                img = Image.open(img_path)
                if img.mode != 'RGB':
                    img = img.convert("RGB")

                img_width, img_height = img.size

                # Calculate dimensions to fit the page while maintaining aspect ratio
                if orientation == "L":
                    # For landscape, swap width and height
                    page_width = height_mm
                    page_height = width_mm
                else:
                    page_width = width_mm
                    page_height = height_mm

                # Calculate scaling factor
                width_ratio = page_width / img_width
                height_ratio = page_height / img_height
                scale = min(width_ratio, height_ratio)

                # Calculate new dimensions
                new_width = img_width * scale
                new_height = img_height * scale

                # Calculate position to center the image
                x = (page_width - new_width) / 2
                y = (page_height - new_height) / 2

                pdf.add_page()
                pdf.image(img_path, x=x, y=y, w=new_width, h=new_height)

                progress["value"] = i
                progress_window.update_idletasks()

            pdf.output(out_path)
            processed_files.append(out_path)
            add_to_recent_files(out_path)
            update_file_lists()
            show_status(f"PDF created: {os.path.basename(out_path)}", "success")
        except Exception as e:
            show_status(f"Error during conversion: {str(e)}", "error")
            logging.error(f"Error during PDF conversion: {str(e)}")
        finally:
            progress_window.destroy()

    except Exception as e:
        show_status(f"Error: {str(e)}", "error")
        logging.error(f"Error in convert_images_to_pdf: {str(e)}")

def batch_convert_images():
    try:
        images = [f for f in file_paths if f.lower().endswith((".png", ".jpg", ".jpeg", ".bmp", ".heic"))]
        if not images:
            show_status("No images selected", "warning")
            return

        output_dir = filedialog.askdirectory(title="Select Output Directory")
        if not output_dir:
            return

        # Create progress bar
        progress_window = tk.Toplevel(root)
        progress_window.title("Batch Converting Images")
        progress_window.geometry("300x100")
        progress_window.resizable(False, False)

        tk.Label(progress_window, text="Batch converting images to PDF...").pack(pady=5)
        progress = ttk.Progressbar(progress_window, orient="horizontal", length=250, mode="determinate")
        progress.pack(pady=5)
        progress["maximum"] = len(images)

        sizes = {"A4": (210, 297), "Letter": (216, 279), "Legal": (216, 356)}
        width_mm, height_mm = sizes.get(paper_size, (210, 297))

        try:
            for i, img_path in enumerate(images, 1):
                pdf = FPDF(orientation, "mm", (width_mm, height_mm))
                img = Image.open(img_path)
                if img.mode != 'RGB':
                    img = img.convert("RGB")

                img_width, img_height = img.size

                # Calculate dimensions to fit the page while maintaining aspect ratio
                if orientation == "L":
                    # For landscape, swap width and height
                    page_width = height_mm
                    page_height = width_mm
                else:
                    page_width = width_mm
                    page_height = height_mm

                # Calculate scaling factor
                width_ratio = page_width / img_width
                height_ratio = page_height / img_height
                scale = min(width_ratio, height_ratio)

                # Calculate new dimensions
                new_width = img_width * scale
                new_height = img_height * scale

                # Calculate position to center the image
                x = (page_width - new_width) / 2
                y = (page_height - new_height) / 2

                pdf.add_page()
                pdf.image(img_path, x=x, y=y, w=new_width, h=new_height)

                base_name = os.path.splitext(os.path.basename(img_path))[0]
                output_path = os.path.join(output_dir, f"{base_name}.pdf")
                pdf.output(output_path)
                processed_files.append(output_path)
                add_to_recent_files(output_path)

                progress["value"] = i
                progress_window.update_idletasks()

            update_file_lists()
            show_status(f"Batch converted {len(images)} images to PDF", "success")
        except Exception as e:
            show_status(f"Error during batch conversion: {str(e)}", "error")
            logging.error(f"Error during batch PDF conversion: {str(e)}")
        finally:
            progress_window.destroy()

    except Exception as e:
        show_status(f"Error: {str(e)}", "error")
        logging.error(f"Error in batch_convert_images: {str(e)}")

def merge_pdfs():
    try:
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
            add_to_recent_files(out_path)
            update_file_lists()
            show_status(f"PDFs merged: {os.path.basename(out_path)}", "success")
        except Exception as e:
            show_status(f"Error: {str(e)}", "error")
            logging.error(f"Error merging PDFs: {str(e)}")
    except Exception as e:
        show_status(f"Error: {str(e)}", "error")
        logging.error(f"Error in merge_pdfs: {str(e)}")

def find_ghostscript():
    gs_paths = [
        "gswin64c.exe", "gswin32c.exe", "gs",
        r"C:\Program Files\gs\gs*\bin\gswin64c.exe",
        r"C:\Program Files (x86)\gs\gs*\bin\gswin32c.exe"
    ]

    for path in gs_paths:
        found = shutil.which(path)
        if found:
            return found

    # Try common installation paths
    for path in glob.glob(r"C:\Program Files\gs\*\bin\gswin64c.exe"):
        if os.path.exists(path):
            return path

    return None

def compress_pdf():
    try:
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

        gs = find_ghostscript()
        if not gs:
            show_status("Ghostscript not found in system PATH", "error")
            return

        cmd = [
            gs, "-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.4", "-dPDFSETTINGS=/ebook",
            "-dNOPAUSE", "-dQUIET", "-dBATCH",
            f"-sOutputFile={save_path}", pdf_to_compress
        ]

        show_status("Compressing PDF (this may take a while)...")

        def run_compression():
            try:
                subprocess.run(cmd, check=True)
                processed_files.append(save_path)
                add_to_recent_files(save_path)
                root.after(0, update_file_lists)
                root.after(0, lambda: show_status(f"PDF compressed: {os.path.basename(save_path)}", "success"))
            except subprocess.CalledProcessError as e:
                root.after(0, lambda: show_status(f"Compression failed: {str(e)}", "error"))
                logging.error(f"Ghostscript compression failed: {str(e)}")

        threading.Thread(target=run_compression, daemon=True).start()
    except Exception as e:
        show_status(f"Error: {str(e)}", "error")
        logging.error(f"Error in compress_pdf: {str(e)}")

def split_pdf_with_preview():
    try:
        pdfs = [f for f in file_paths if f.lower().endswith('.pdf')]
        if not pdfs:
            show_status("No PDFs to split", "warning")
            return

        if len(pdfs) > 1:
            index = select_pdf_dialog(pdfs)
            if index is None:
                return
            pdf_to_split = pdfs[index]
        else:
            pdf_to_split = pdfs[0]

        preview_window = tk.Toplevel(root)
        preview_window.title(f"Split PDF: {os.path.basename(pdf_to_split)}")
        preview_window.geometry("1200x500")
        preview_window.resizable(False, False)
        preview_window.configure(bg=DARK_BG)

        # Main container
        main_container = tk.Frame(preview_window, bg=DARK_BG)
        main_container.pack(fill="both", expand=True, padx=10, pady=10)

        # Frame untuk canvas dan scrollbar
        canvas_frame = tk.Frame(main_container, bg=DARK_BG)
        canvas_frame.pack(fill="both", expand=True)

        # Vertical scrollbar
        v_scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical")
        v_scrollbar.pack(side="right", fill="y")

        # Canvas untuk preview
        canvas = tk.Canvas(
            canvas_frame,
            bg=DARK_BG,
            highlightthickness=0,
            yscrollcommand=v_scrollbar.set
        )
        canvas.pack(side="left", fill="both", expand=True)
        v_scrollbar.config(command=canvas.yview)

        # Frame untuk halaman PDF
        pages_frame = tk.Frame(canvas, bg=DARK_BG)
        canvas.create_window((1, 1), window=pages_frame, anchor="nw")

        # Variabel untuk menyimpan referensi
        page_vars = []
        thumbnail_refs = []

        def configure_canvas(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfigure("all", width=event.width-20)

        canvas.bind('<Configure>', configure_canvas)

        def smooth_scroll(event):
            if event.delta:
                canvas.yview_scroll(int(-1*(event.delta/120)), "units")
            return "break"

        canvas.bind_all("<MouseWheel>", smooth_scroll)

        def generate_previews():
            try:
                doc = fitz.open(pdf_to_split)
                page_count = len(doc)
                preview_images = []

                # Ukuran thumbnail tetap
                thumb_width = 180
                thumb_height = 250

                # Buat semua gambar terlebih dahulu
                for page_num in range(page_count):
                    page = doc.load_page(page_num)
                    pix = page.get_pixmap(dpi=100)
                    img = Image.open(io.BytesIO(pix.tobytes("ppm")))
                    img.thumbnail((thumb_width, thumb_height), Image.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    preview_images.append((page_num, photo))

                # Buat GUI elements
                for page_num, photo in preview_images:
                    row = page_num // 5
                    col = page_num % 5

                    # Frame untuk setiap halaman dengan border
                    page_container = tk.Frame(
                        pages_frame,
                        bg=DARK_BG,
                        bd=1,
                        relief="groove",
                        padx=5,
                        pady=5
                    )
                    page_container.grid(
                        row=row,
                        column=col,
                        padx=5,
                        pady=5,
                        sticky="nsew"
                    )

                    # Variabel untuk checkbox
                    var = tk.BooleanVar(value=True)
                    page_vars.append(var)

                    # Fungsi untuk toggle checkbox
                    def toggle_check(var=var):
                        var.set(not var.get())

                    # Bind seluruh frame untuk toggle checkbox
                    page_container.bind("<Button-1>", lambda e, t=toggle_check: t())

                    # Frame untuk kontrol (checkbox dan nomor halaman)
                    control_frame = tk.Frame(page_container, bg=DARK_BG)
                    control_frame.pack(fill="x", padx=5, pady=(5,0))
                    control_frame.bind("<Button-1>", lambda e, t=toggle_check: t())

                    # Checkbox yang lebih besar dengan warna putih
                    cb = tk.Checkbutton(
                        control_frame,
                        variable=var,
                        bg=DARK_BG,
                        activebackground=DARK_BG,
                        selectcolor="white",  # Warna putih ketika dipilih
                        indicatoron=True,
                        bd=0,
                        highlightthickness=0,
                        width=4,  # Lebih besar
                        height=2   # Lebih tinggi
                    )
                    cb.pack(side="left")
                    cb.bind("<Button-1>", lambda e: "break")  # Mencegah event ganda

                    # Label nomor halaman
                    page_label = tk.Label(
                        control_frame,
                        text=f"Page {page_num+1}",
                        bg=DARK_BG,
                        fg=DARK_FG,
                        font=("Segoe UI", 9)
                    )
                    page_label.pack(side="left", padx=5)
                    page_label.bind("<Button-1>", lambda e, t=toggle_check: t())

                    # Frame untuk preview gambar
                    preview_frame = tk.Frame(
                        page_container,
                        bg="white",
                        bd=1,
                        relief="sunken"
                    )
                    preview_frame.pack(fill="both", expand=True, padx=5, pady=(0,5))
                    preview_frame.bind("<Button-1>", lambda e, t=toggle_check: t())

                    # Label untuk gambar
                    label = tk.Label(
                        preview_frame,
                        image=photo,
                        bg="white",
                        bd=0
                    )
                    label.image = photo
                    label.pack(fill="both", expand=True)
                    label.bind("<Button-1>", lambda e, t=toggle_check: t())

                    thumbnail_refs.append(photo)

                doc.close()
                pages_frame.update_idletasks()
                canvas.config(scrollregion=canvas.bbox("all"))
                canvas.focus_set()

            except Exception as e:
                messagebox.showerror("Error", f"Failed to generate previews: {str(e)}")
                preview_window.destroy()
                logging.error(f"Error generating PDF previews: {str(e)}")

        # Frame untuk tombol di bagian bawah
        button_frame = tk.Frame(main_container, bg=DARK_BG, height=60)
        button_frame.pack_propagate(False)
        button_frame.pack(fill="x", pady=(10,0))

        # Container untuk tombol di tengah
        button_container = tk.Frame(button_frame, bg=DARK_BG)
        button_container.place(relx=0.5, rely=0.5, anchor="center")

        # Style untuk tombol
        btn_style = {
            "style": "Small.TButton",
            "width": 12,
            "padding": 5
        }

        # Tombol Select All
        ttk.Button(
            button_container,
            text="Select All",
            command=lambda: [var.set(True) for var in page_vars],
            **btn_style
        ).pack(side="left", padx=5)

        # Tombol Deselect All
        ttk.Button(
            button_container,
            text="Deselect All",
            command=lambda: [var.set(False) for var in page_vars],
            **btn_style
        ).pack(side="left", padx=5)

        # Tombol Cancel
        ttk.Button(
            button_container,
            text="Cancel",
            command=preview_window.destroy,
            **btn_style
        ).pack(side="left", padx=5)

        # Tombol Split Selected
        ttk.Button(
            button_container,
            text="Split Selected",
            command=lambda: split_selected(pdf_to_split, page_vars, preview_window),
            **btn_style
        ).pack(side="left", padx=5)

        # Generate previews
        threading.Thread(target=generate_previews, daemon=True).start()

    except Exception as e:
        show_status(f"Error: {str(e)}", "error")
        logging.error(f"Error in split_pdf_with_preview: {str(e)}")

def split_selected(pdf_path, page_vars, window):
    selected_pages = [i+1 for i, var in enumerate(page_vars) if var.get()]
    if not selected_pages:
        messagebox.showwarning("Warning", "No pages selected")
        return

    output_path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF Files", "*.pdf")],
        title="Save Split PDF As"
    )
    if not output_path:
        return

    try:
        reader = PdfReader(pdf_path)
        writer = PdfWriter()

        for page_num in selected_pages:
            writer.add_page(reader.pages[page_num-1])

        with open(output_path, "wb") as f:
            writer.write(f)

        processed_files.append(output_path)
        add_to_recent_files(output_path)
        update_file_lists()
        show_status(f"PDF split saved: {os.path.basename(output_path)}", "success")
        window.destroy()
    except Exception as e:
        messagebox.showerror("Error", f"Failed to split PDF: {str(e)}")
        logging.error(f"Error splitting PDF: {str(e)}")
def edit_pdf_metadata():
    try:
        pdfs = [f for f in file_paths if f.lower().endswith('.pdf')]
        if not pdfs:
            show_status("No PDFs selected", "warning")
            return

        if len(pdfs) > 1:
            index = select_pdf_dialog(pdfs)
            if index is None:
                return
            pdf_path = pdfs[index]
        else:
            pdf_path = pdfs[0]

        metadata_window = tk.Toplevel(root)
        metadata_window.title(f"Edit Metadata: {os.path.basename(pdf_path)}")
        metadata_window.geometry("500x350")
        metadata_window.resizable(False, False)
        metadata_window.configure(bg=DARK_BG)

        # Read current metadata
        try:
            reader = PdfReader(pdf_path)
            meta = reader.metadata or {}
            current_title = meta.get('/Title', '')
            current_author = meta.get('/Author', '')
            current_subject = meta.get('/Subject', '')
            current_keywords = meta.get('/Keywords', '')
        except Exception as e:
            messagebox.showerror("Error", f"Failed to read PDF metadata: {str(e)}")
            metadata_window.destroy()
            return

        # Create form
        form_frame = tk.Frame(metadata_window, bg=DARK_BG, padx=10, pady=10)
        form_frame.pack(fill="both", expand=True)

        tk.Label(form_frame, text="Title:", bg=DARK_BG, fg=DARK_FG).grid(row=0, column=0, sticky="e", pady=5)
        title_entry = tk.Entry(form_frame, width=20)
        title_entry.grid(row=0, column=1, sticky="w", pady=5)
        title_entry.insert(0, current_title)

        tk.Label(form_frame, text="Author:", bg=DARK_BG, fg=DARK_FG).grid(row=1, column=0, sticky="e", pady=5)
        author_entry = tk.Entry(form_frame, width=20)
        author_entry.grid(row=1, column=1, sticky="w", pady=5)
        author_entry.insert(0, current_author)

        tk.Label(form_frame, text="Subject:", bg=DARK_BG, fg=DARK_FG).grid(row=2, column=0, sticky="e", pady=5)
        subject_entry = tk.Entry(form_frame, width=20)
        subject_entry.grid(row=2, column=1, sticky="w", pady=5)
        subject_entry.insert(0, current_subject)

        tk.Label(form_frame, text="Keywords:", bg=DARK_BG, fg=DARK_FG).grid(row=3, column=0, sticky="e", pady=5)
        keywords_entry = tk.Entry(form_frame, width=20)
        keywords_entry.grid(row=3, column=1, sticky="w", pady=5)
        keywords_entry.insert(0, current_keywords)

        def save_metadata():
            try:
                # Create a copy of the PDF with new metadata
                default_name = os.path.splitext(os.path.basename(pdf_path))[0] + "_with_metadata.pdf"
                save_path = filedialog.asksaveasfilename(
                    defaultextension=".pdf",
                    initialfile=default_name,
                    filetypes=[("PDF Files", "*.pdf")],
                    title="Save PDF With New Metadata As"
                )
                if not save_path:
                    return

                reader = PdfReader(pdf_path)
                writer = PdfWriter()

                # Copy all pages
                for page in reader.pages:
                    writer.add_page(page)

                # Add new metadata
                writer.add_metadata({
                    '/Title': title_entry.get(),
                    '/Author': author_entry.get(),
                    '/Subject': subject_entry.get(),
                    '/Keywords': keywords_entry.get(),
                    '/Creator': 'PDF Tool',
                    '/Producer': 'PDF Tool',
                    '/CreationDate': datetime.now().strftime("D:%Y%m%d%H%M%S")
                })

                with open(save_path, "wb") as f:
                    writer.write(f)

                processed_files.append(save_path)
                add_to_recent_files(save_path)
                update_file_lists()
                show_status(f"PDF with new metadata saved: {os.path.basename(save_path)}", "success")
                metadata_window.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save PDF with new metadata: {str(e)}")
                logging.error(f"Error saving PDF metadata: {str(e)}")

        button_frame = tk.Frame(metadata_window, bg=DARK_BG)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text="Cancel", command=metadata_window.destroy).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Save", command=save_metadata, style="Accent.TButton").pack(side="left", padx=5)

    except Exception as e:
        show_status(f"Error: {str(e)}", "error")
        logging.error(f"Error in edit_pdf_metadata: {str(e)}")

def add_watermark():
    try:
        # Get selected PDF
        pdf_path = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if not pdf_path:
            return

        watermark_window = tk.Toplevel()
        watermark_window.title("PDF Watermark Tool")
        watermark_window.geometry("1000x650")
        watermark_window.resizable(False, False)
        watermark_window.configure(bg=DARK_BG)

        # Document dimensions
        A4_WIDTH, A4_HEIGHT = 595, 842  # A4 at 72 DPI
        PREVIEW_SCALE = 0.5  # 50% scale for preview
        preview_width, preview_height = int(A4_WIDTH * PREVIEW_SCALE), int(A4_HEIGHT * PREVIEW_SCALE)

        # Control variables
        watermark_type = tk.StringVar(value="text")
        opacity_var = tk.IntVar(value=150)
        scale_var = tk.IntVar(value=100)
        rotation_var = tk.IntVar(value=45)
        text_var = tk.StringVar(value="CONFIDENTIAL")
        image_path_var = tk.StringVar()
        font_size_var = tk.IntVar(value=60)
        pos_x = tk.IntVar(value=preview_width//2)
        pos_y = tk.IntVar(value=preview_height//2)

        # Load and prepare PDF preview
        doc = fitz.open(pdf_path)
        page = doc.load_page(0)
        pdf_width, pdf_height = page.rect.width, page.rect.height
        scale = min(A4_WIDTH/pdf_width, A4_HEIGHT/pdf_height)
        mat = fitz.Matrix(scale * PREVIEW_SCALE, scale * PREVIEW_SCALE)
        pix = page.get_pixmap(matrix=mat)
        pdf_img = Image.open(io.BytesIO(pix.tobytes("ppm")))
        doc.close()

        # Main UI frames
        main_frame = tk.Frame(watermark_window, bg=DARK_BG)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        control_frame = tk.Frame(main_frame, bg=DARK_BG, width=300)
        control_frame.pack(side="left", fill="y")

        preview_frame = tk.Frame(main_frame, bg=DARK_BG)
        preview_frame.pack(side="right", fill="both", expand=True)

        # Preview canvas
        preview_canvas = tk.Canvas(
            preview_frame,
            bg="white",
            width=preview_width,
            height=preview_height,
            highlightthickness=1,
            highlightbackground="gray"
        )
        preview_canvas.pack(pady=10)

        # Display PDF preview
        pdf_photo = ImageTk.PhotoImage(pdf_img)
        preview_canvas.create_image(0, 0, anchor="nw", image=pdf_photo)
        preview_canvas.pdf_image = pdf_photo

        # Watermark generation
        def generate_watermark(for_preview=True):
            size = (preview_width, preview_height) if for_preview else (A4_WIDTH, A4_HEIGHT)
            watermark = Image.new("RGBA", size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(watermark)

            # Calculate positions and sizes
            if for_preview:
                x, y = pos_x.get(), pos_y.get()
                font_size = font_size_var.get()
                img_scale = scale_var.get() / 100
            else:
                x, y = pos_x.get() / PREVIEW_SCALE, pos_y.get() / PREVIEW_SCALE
                font_size = font_size_var.get() / PREVIEW_SCALE
                img_scale = (scale_var.get() / 100) / PREVIEW_SCALE

            if watermark_type.get() == "text":
                try:
                    font = ImageFont.truetype("arial.ttf", int(font_size))
                except:
                    font = ImageFont.load_default()

                draw.text(
                    (x, y),
                    text_var.get(),
                    fill=(0, 0, 0, opacity_var.get()),
                    font=font
                )

                # Apply rotation
                watermark = watermark.rotate(
                    rotation_var.get(),
                    center=(x, y),
                    resample=Image.BICUBIC,
                    expand=False
                )
            else:
                if image_path_var.get() and os.path.exists(image_path_var.get()):
                    img = Image.open(image_path_var.get()).convert('RGBA')
                    img = img.resize(
                        (int(img.width * img_scale),
                        int(img.height * img_scale)),
                        Image.LANCZOS
                    )

                    alpha = img.split()[3]
                    alpha = alpha.point(lambda p: p * opacity_var.get() / 255)
                    img.putalpha(alpha)
                    watermark.paste(img, (int(x), int(y)), img)

            return watermark

        # Drag and drop
        drag_data = {"x": 0, "y": 0, "item": None}

        def start_drag(event):
            if preview_canvas.find_withtag("current"):
                drag_data["x"] = event.x
                drag_data["y"] = event.y
                drag_data["item"] = preview_canvas.find_withtag("current")[0]

        def during_drag(event):
            if drag_data["item"]:
                dx = event.x - drag_data["x"]
                dy = event.y - drag_data["y"]
                preview_canvas.move(drag_data["item"], dx, dy)
                drag_data["x"] = event.x
                drag_data["y"] = event.y
                pos_x.set(int(preview_canvas.coords(drag_data["item"])[0]))
                pos_y.set(int(preview_canvas.coords(drag_data["item"])[1]))

        def stop_drag(event):
            drag_data["item"] = None

        preview_canvas.bind("<ButtonPress-1>", start_drag)
        preview_canvas.bind("<B1-Motion>", during_drag)
        preview_canvas.bind("<ButtonRelease-1>", stop_drag)

        # Update preview
        watermark_id = None
        def update_preview(*args):
            nonlocal watermark_id
            watermark_img = generate_watermark(for_preview=True)
            watermark_photo = ImageTk.PhotoImage(watermark_img)

            if watermark_id:
                preview_canvas.delete(watermark_id)

            watermark_id = preview_canvas.create_image(0, 0, anchor="nw", image=watermark_photo)
            preview_canvas.watermark_image = watermark_photo

        # Control Panel
        # 1. Watermark Type
        type_frame = tk.LabelFrame(control_frame, text="Watermark Type", bg=DARK_BG, fg=DARK_FG)
        type_frame.pack(fill="x", pady=5, padx=5)

        ttk.Radiobutton(type_frame, text="Text", variable=watermark_type, value="text", command=update_preview).pack(anchor="w", padx=5, pady=2)
        ttk.Radiobutton(type_frame, text="Image", variable=watermark_type, value="image", command=update_preview).pack(anchor="w", padx=5, pady=2)

        # 2. Text Options
        text_frame = tk.LabelFrame(control_frame, text="Text Options", bg=DARK_BG, fg=DARK_FG)
        text_frame.pack(fill="x", pady=5, padx=5)

        tk.Label(text_frame, text="Text:", bg=DARK_BG, fg=DARK_FG).grid(row=0, column=0, sticky="w", pady=2)
        ttk.Entry(text_frame, textvariable=text_var).grid(row=0, column=1, sticky="ew", pady=2, columnspan=2)
        text_var.trace("w", update_preview)

        tk.Label(text_frame, text="Font Size:", bg=DARK_BG, fg=DARK_FG).grid(row=1, column=0, sticky="w", pady=2)
        ttk.Scale(text_frame, from_=10, to=200, variable=font_size_var, command=lambda _: update_preview()).grid(row=1, column=1, sticky="ew", pady=2)
        ttk.Label(text_frame, textvariable=font_size_var, width=4).grid(row=1, column=2, padx=5)

        # 3. Image Options
        image_frame = tk.LabelFrame(control_frame, text="Image Options", bg=DARK_BG, fg=DARK_FG)

        def toggle_image_options():
            if watermark_type.get() == "image":
                image_frame.pack(fill="x", pady=5, padx=5)
            else:
                image_frame.pack_forget()

        watermark_type.trace("w", lambda *_: toggle_image_options())

        tk.Label(image_frame, text="Image Path:", bg=DARK_BG, fg=DARK_FG).grid(row=0, column=0, sticky="w", pady=2)
        ttk.Entry(image_frame, textvariable=image_path_var).grid(row=0, column=1, sticky="ew", pady=2)

        def browse_image():
            path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp")])
            if path:
                image_path_var.set(path)
                update_preview()

        ttk.Button(image_frame, text="Browse", command=browse_image).grid(row=0, column=2, padx=5)

        # 4. Watermark Settings
        settings_frame = tk.LabelFrame(control_frame, text="Watermark Settings", bg=DARK_BG, fg=DARK_FG)
        settings_frame.pack(fill="x", pady=5, padx=5)

        tk.Label(settings_frame, text="Opacity (0-255):", bg=DARK_BG, fg=DARK_FG).grid(row=0, column=0, sticky="w", pady=2)
        ttk.Scale(settings_frame, from_=0, to=255, variable=opacity_var, command=lambda _: update_preview()).grid(row=0, column=1, sticky="ew", pady=2)
        ttk.Label(settings_frame, textvariable=opacity_var, width=4).grid(row=0, column=2, padx=5)

        tk.Label(settings_frame, text="Scale (%):", bg=DARK_BG, fg=DARK_FG).grid(row=1, column=0, sticky="w", pady=2)
        ttk.Scale(settings_frame, from_=10, to=200, variable=scale_var, command=lambda _: update_preview()).grid(row=1, column=1, sticky="ew", pady=2)
        ttk.Label(settings_frame, textvariable=scale_var, width=4).grid(row=1, column=2, padx=5)

        tk.Label(settings_frame, text="Rotation:", bg=DARK_BG, fg=DARK_FG).grid(row=2, column=0, sticky="w", pady=2)
        ttk.Scale(settings_frame, from_=0, to=360, variable=rotation_var, command=lambda _: update_preview()).grid(row=2, column=1, sticky="ew", pady=2)
        ttk.Label(settings_frame, textvariable=rotation_var, width=4).grid(row=2, column=2, padx=5)

        # 5. Position
        pos_frame = tk.LabelFrame(control_frame, text="Position", bg=DARK_BG, fg=DARK_FG)
        pos_frame.pack(fill="x", pady=5, padx=5)

        tk.Label(pos_frame, text="Drag to position", bg=DARK_BG, fg=DARK_FG).pack(pady=5)
        tk.Label(pos_frame, text="X:", bg=DARK_BG, fg=DARK_FG).pack()
        tk.Label(pos_frame, textvariable=pos_x, bg=DARK_BG, fg=ACCENT_COLOR).pack()
        tk.Label(pos_frame, text="Y:", bg=DARK_BG, fg=DARK_FG).pack()
        tk.Label(pos_frame, textvariable=pos_y, bg=DARK_BG, fg=ACCENT_COLOR).pack()

        # 6. Actions
        button_frame = tk.Frame(control_frame, bg=DARK_BG)
        button_frame.pack(fill="x", pady=10)

        def apply_watermark():
            try:
                output_path = filedialog.asksaveasfilename(
                    defaultextension=".pdf",
                    filetypes=[("PDF Files", "*.pdf")],
                    initialfile=f"watermarked_{os.path.basename(pdf_path)}"
                )
                if not output_path:
                    return

                reader = PdfReader(pdf_path)
                writer = PdfWriter()

                # Generate final watermark
                watermark_img = generate_watermark(for_preview=False)

                # Convert to PDF
                watermark_bytes = io.BytesIO()
                watermark_img.save(watermark_bytes, format="PDF")
                watermark_page = PdfReader(watermark_bytes).pages[0]

                # Apply to all pages with correct scaling
                for page in reader.pages:
                    page_width = page.mediabox.width
                    page_height = page.mediabox.height
                    scale_x = page_width / A4_WIDTH
                    scale_y = page_height / A4_HEIGHT

                    # Transform to fit original page size
                    watermark_page.add_transformation([scale_x, 0, 0, scale_y, 0, 0])
                    page.merge_page(watermark_page)
                    writer.add_page(page)

                # Save PDF
                with open(output_path, "wb") as f:
                    writer.write(f)

                messagebox.showinfo("Success", f"Watermarked PDF saved to:\n{output_path}")
                watermark_window.destroy()

            except Exception as e:
                messagebox.showerror("Error", f"Failed to apply watermark:\n{str(e)}")

        ttk.Button(button_frame, text="Apply Watermark", command=apply_watermark).pack(fill="x", pady=5)
        ttk.Button(button_frame, text="Cancel", command=watermark_window.destroy).pack(fill="x", pady=5)

        # Initial setup
        toggle_image_options()
        update_preview()

    except Exception as e:
        messagebox.showerror("Error", f"Failed to initialize watermark tool:\n{str(e)}")

def show_recent_files():
    if not recent_files:
        messagebox.showinfo("Recent Files", "No recent files found")
        return

    # Buat jendela jika belum ada
    if not hasattr(show_recent_files, 'dialog') or not show_recent_files.dialog.winfo_exists():
        show_recent_files.dialog = tk.Toplevel(root)
        dialog = show_recent_files.dialog
        dialog.title("Recent Files")
        dialog.geometry("700x400")
        dialog.resizable(True, True)
        dialog.configure(bg=DARK_BG)

        # Style untuk Treeview
        local_style = ttk.Style()
        local_style.configure("Treeview",
                            background=DARK_SECONDARY,
                            foreground=DARK_FG,
                            fieldbackground=DARK_SECONDARY,
                            bordercolor="white",
                            borderwidth=1)
        local_style.configure("Treeview.Heading",
                            background=DARK_SECONDARY,
                            foreground=DARK_FG,
                            relief="solid",
                            bordercolor="white",
                            borderwidth=1)
        local_style.map("Treeview",
                      background=[('selected', ACCENT_COLOR)],
                      foreground=[('selected', 'white')],
                      bordercolor=[('selected', 'black')])

        # Frame untuk tabel
        table_container = tk.Frame(dialog, bg="black")
        table_container.pack(fill="both", expand=True, padx=10, pady=10)

        tree_frame = tk.Frame(table_container, bg="black")
        tree_frame.pack(fill="both", expand=True, padx=1, pady=1)

        # Buat Treeview
        dialog.tree = ttk.Treeview(
            tree_frame,
            columns=("filename", "path"),
            show="headings",
            selectmode="browse",
            style="Treeview"
        )

        dialog.scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=dialog.tree.yview)
        dialog.tree.configure(yscrollcommand=dialog.scrollbar.set)

        dialog.scrollbar.pack(side="right", fill="y")
        dialog.tree.pack(side="left", fill="both", expand=True)

        dialog.tree.column("filename", width=200, anchor="w")
        dialog.tree.column("path", width=450, anchor="w")

        dialog.tree.heading("filename", text="File Name")
        dialog.tree.heading("path", text="Location")

        dialog.tree.tag_configure('gridline', background=DARK_SECONDARY)

        # Frame untuk tombol
        button_frame = tk.Frame(dialog, bg=DARK_BG)
        button_frame.pack(fill="x", padx=10, pady=(0,10))

        btn_style = {"style": "Small.TButton", "width": 10}

        ttk.Button(button_frame, text="Open", command=lambda: open_selected(dialog), **btn_style).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Remove", command=lambda: remove_selected(dialog), **btn_style).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Refresh", command=lambda: refresh_table(dialog), **btn_style).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Close", command=dialog.destroy, **btn_style).pack(side="right", padx=5)

    # Isi/refresh tabel
    refresh_table(show_recent_files.dialog)
    show_recent_files.dialog.deiconify()
    show_recent_files.dialog.lift()

def refresh_table(dialog):
    """Memperbarui isi tabel tanpa merusak widget"""
    # Simpan posisi scroll
    scroll_position = dialog.tree.yview()

    # Hapus semua item yang ada
    dialog.tree.delete(*dialog.tree.get_children())

    # Tambahkan data terbaru
    for path in recent_files:
        if os.path.exists(path):
            filename = os.path.basename(path)
            dialog.tree.insert("", "end", values=(filename, path), tags=('gridline',))

    # Kembalikan posisi scroll
    dialog.tree.yview_moveto(scroll_position[0])

def open_selected(dialog):
    selected_item = dialog.tree.focus()
    if selected_item:
        selected_path = dialog.tree.item(selected_item)["values"][1]
        if os.path.exists(selected_path):
            if selected_path not in file_paths:
                file_paths.append(selected_path)
                update_file_lists()
                show_status(f"Added recent file: {os.path.basename(selected_path)}", "info")
        else:
            messagebox.showwarning("File Not Found", "The selected file no longer exists")
            recent_files.remove(selected_path)
            save_recent_files()
            refresh_table(dialog)
    else:
        messagebox.showwarning("No Selection", "Please select a file to open")

def remove_selected(dialog):
    selected_item = dialog.tree.focus()
    if selected_item:
        selected_path = dialog.tree.item(selected_item)["values"][1]
        recent_files.remove(selected_path)
        save_recent_files()
        refresh_table(dialog)
    else:
        messagebox.showwarning("No Selection", "Please select a file to remove")

def select_pdf_dialog(pdf_list):
    dialog = tk.Toplevel(root)
    dialog.title("Select PDF")
    dialog.geometry("400x300")
    dialog.resizable(False, False)
    dialog.transient(root)
    dialog.grab_set()
    dialog.configure(bg=DARK_BG)

    tk.Label(dialog, text="Choose PDF to process:", bg=DARK_BG, fg=DARK_FG, font=("Segoe UI", 10)).pack(pady=10)

    frame = tk.Frame(dialog, bg=DARK_BG)
    frame.pack(fill="both", expand=True, padx=10)

    scrollbar = ttk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    lb = tk.Listbox(frame, yscrollcommand=scrollbar.set, bg=DARK_BG, fg=DARK_FG, selectbackground=ACCENT_COLOR, selectforeground="white", font=("Segoe UI", 10), relief="flat", highlightthickness=0)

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

    ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side="left", padx=5)
    ttk.Button(btn_frame, text="OK", command=confirm, style="Accent.TButton").pack(side="left", padx=5)

    dialog.wait_window()
    return result["index"]

def set_orientation(value):
    global orientation
    orientation = value

def set_paper_size(value):
    global paper_size
    paper_size = value

def create_gui():
    global root, original_files_frame, processed_files_frame, status_label

    root = tk.Tk()
    root.title("PDF Tool")
    root.geometry("550x650")
    root.resizable(False, False)
    root.configure(bg=DARK_BG)

    # Load recent files
    load_recent_files()

    # Configure style
    style = ttk.Style()
    style.theme_use('clam')

    style.configure('.', background=DARK_BG, foreground=DARK_FG)
    style.configure('TButton', background=DARK_SECONDARY, foreground=DARK_FG, borderwidth=1, focusthickness=3, focuscolor='none')
    style.map('TButton', background=[('active', ACCENT_COLOR)])
    style.configure('Accent.TButton', background=ACCENT_COLOR, foreground='white')
    style.map('Accent.TButton', background=[('active', '#2980b9')])
    style.configure('Small.TButton', background=DARK_SECONDARY, foreground=DARK_FG, font=("Segoe UI", 8))
    style.configure('TFrame', background=DARK_BG)
    style.configure('TLabel', background=DARK_BG, foreground=COLOUR_RANDOM)
    style.configure('TCombobox', fieldbackground=DARK_SECONDARY, foreground=DARK_FG)
    style.configure('TRadiobutton', background=DARK_BG, foreground=DARK_FG)

    # Create menu
    menubar = tk.Menu(root)

    # File menu
    filemenu = tk.Menu(menubar, tearoff=0)
    filemenu.add_command(label="Add Files", command=add_file)
    filemenu.add_command(label="Recent Files", command=show_recent_files)
    filemenu.add_separator()
    filemenu.add_command(label="Exit", command=root.quit)
    menubar.add_cascade(label="File", menu=filemenu)

    # Edit menu
    editmenu = tk.Menu(menubar, tearoff=0)
    editmenu.add_command(label="Select All Original", command=select_all_original)
    editmenu.add_command(label="Select All Processed", command=select_all_processed)
    editmenu.add_separator()
    editmenu.add_command(label="Remove Selected", command=remove_selected_files)
    menubar.add_cascade(label="Edit", menu=editmenu)

    # Tools menu
    toolsmenu = tk.Menu(menubar, tearoff=0)
    toolsmenu.add_command(label="Edit PDF Metadata", command=lambda: threading.Thread(target=edit_pdf_metadata, daemon=True).start())
    toolsmenu.add_command(label="Add Watermark", command=lambda: threading.Thread(target=add_watermark, daemon=True).start())
    menubar.add_cascade(label="Tools", menu=toolsmenu)

    root.config(menu=menubar)

    # Header
    header_frame = tk.Frame(root, bg=ACCENT_COLOR)
    header_frame.pack(fill="x", padx=0, pady=0)

    tk.Label(header_frame, text="PDF Tool v4.0", font=("Segoe UI", 18, "bold"), bg=ACCENT_COLOR, fg="white", padx=20, pady=10).pack(side="left")
    tk.Label(header_frame, text="BY M.Echan Hardinata", font=("Segoe UI", 9), bg=ACCENT_COLOR, fg="white").pack(side="right", padx=20)

    # Main content
    main_frame = tk.Frame(root, bg=DARK_BG)
    main_frame.pack(fill="both", expand=True, padx=20, pady=10)

    # Original files section
    original_files_lf = tk.LabelFrame(main_frame, text="Original Files", bg=DARK_BG, fg=DARK_FG, font=("Segoe UI", 10, "bold"), padx=10, pady=10)
    original_files_lf.pack(fill="x", pady=(0, 10))

    btn_group = tk.Frame(original_files_lf, bg=DARK_BG)
    btn_group.pack(fill="x", pady=5)

    ttk.Button(btn_group, text="Add Files", command=add_file, style="Small.TButton").pack(side="left", padx=(0, 5), fill="x", expand=True)
    ttk.Button(btn_group, text="Remove", command=remove_selected_files, width=8, style="Small.TButton").pack(side="left", padx=5)
    ttk.Button(btn_group, text="Select All", command=select_all_original, width=8, style="Small.TButton").pack(side="left", padx=(0, 5))

    original_list_container = tk.Frame(original_files_lf, bg=DARK_BG, height=80)
    original_list_container.pack_propagate(False)
    original_list_container.pack(fill="both", expand=True)

    original_canvas = tk.Canvas(original_list_container, bg=DARK_BG, highlightthickness=0)
    original_scrollbar = ttk.Scrollbar(original_list_container, orient="vertical", command=original_canvas.yview)
    original_files_frame = tk.Frame(original_canvas, bg=DARK_BG)

    original_files_frame.bind("<Configure>", lambda e: original_canvas.configure(scrollregion=original_canvas.bbox("all")))

    original_canvas.create_window((0, 0), window=original_files_frame, anchor="nw")
    original_canvas.configure(yscrollcommand=original_scrollbar.set)

    original_scrollbar.pack(side="right", fill="y")
    original_canvas.pack(side="left", fill="both", expand=True)

    # Processed files section
    processed_files_lf = tk.LabelFrame(main_frame, text="Processed Files", bg=DARK_BG, fg=DARK_FG, font=("Segoe UI", 10, "bold"), padx=10, pady=10)
    processed_files_lf.pack(fill="x", pady=(0, 10))

    processed_btn_group = tk.Frame(processed_files_lf, bg=DARK_BG)
    processed_btn_group.pack(fill="x", pady=5)

    ttk.Button(processed_btn_group, text="Select All", command=select_all_processed, width=8, style="Small.TButton").pack(side="left", padx=(0, 5))

    processed_list_container = tk.Frame(processed_files_lf, bg=DARK_BG, height=60)
    processed_list_container.pack_propagate(False)
    processed_list_container.pack(fill="both", expand=True)

    processed_canvas = tk.Canvas(processed_list_container, bg=DARK_BG, highlightthickness=0)
    processed_scrollbar = ttk.Scrollbar(processed_list_container, orient="vertical", command=processed_canvas.yview)
    processed_files_frame = tk.Frame(processed_canvas, bg=DARK_BG)

    processed_files_frame.bind("<Configure>", lambda e: processed_canvas.configure(scrollregion=processed_canvas.bbox("all")))

    processed_canvas.create_window((0, 0), window=processed_files_frame, anchor="nw")
    processed_canvas.configure(yscrollcommand=processed_scrollbar.set)

    processed_scrollbar.pack(side="right", fill="y")
    processed_canvas.pack(side="left", fill="both", expand=True)

    # Operations section
    ops_frame = tk.LabelFrame(main_frame, text="PDF Operations", bg=DARK_BG, fg=DARK_FG, font=("Segoe UI", 10, "bold"), padx=10, pady=10)
    ops_frame.pack(fill="x", pady=(0, 10))

    ops_btn_frame = tk.Frame(ops_frame, bg=DARK_BG)
    ops_btn_frame.pack(fill="x", pady=5)

    ttk.Button(ops_btn_frame, text="Convert", command=lambda: threading.Thread(target=convert_images_to_pdf, daemon=True).start(), style="Small.TButton", width=8).pack(side="left", padx=2, fill="x", expand=True)
    ttk.Button(ops_btn_frame, text="Bch Convert", command=lambda: threading.Thread(target=batch_convert_images, daemon=True).start(), style="Small.TButton", width=10).pack(side="left", padx=2, fill="x", expand=True)
    ttk.Button(ops_btn_frame, text="Merge", command=lambda: threading.Thread(target=merge_pdfs, daemon=True).start(), style="Small.TButton", width=8).pack(side="left", padx=2, fill="x", expand=True)
    ttk.Button(ops_btn_frame, text="Compress", command=lambda: threading.Thread(target=compress_pdf, daemon=True).start(), style="Small.TButton", width=8).pack(side="left", padx=2, fill="x", expand=True)
    ttk.Button(ops_btn_frame, text="Split", command=lambda: threading.Thread(target=split_pdf_with_preview, daemon=True).start(), style="Small.TButton", width=8).pack(side="left", padx=2, fill="x", expand=True)


    # Settings section
    settings_frame = tk.LabelFrame(main_frame, text="Settings", bg=DARK_BG, fg=DARK_FG, font=("Segoe UI", 10, "bold"), padx=10, pady=10)
    settings_frame.pack(fill="x", pady=(0, 10))

    settings_container = tk.Frame(settings_frame, bg=DARK_BG)
    settings_container.pack(fill="x")

    # Frame untuk orientasi (sekarang menggunakan dropdown)
    orient_frame = tk.Frame(settings_container, bg=DARK_BG)
    orient_frame.pack(side="left", padx=10, fill="x", expand=True)

    ttk.Label(orient_frame, text="Orientation:", font=("Segoe UI", 9)).pack(anchor="w")

    orient_var = tk.StringVar(value=orientation)

    # Style untuk Combobox orientasi
    style.configure('TCombobox',
                  fieldbackground=DARK_SECONDARY,
                  foreground=DARK_FG,
                  background=DARK_SECONDARY,
                  selectbackground=ACCENT_COLOR,
                  selectforeground='white',
                  arrowsize=12)

    style.map('TCombobox',
             fieldbackground=[('readonly', DARK_SECONDARY)],
             selectbackground=[('readonly', ACCENT_COLOR)],
             selectforeground=[('readonly', 'white')])

    orient_menu = ttk.Combobox(orient_frame,
                             textvariable=orient_var,
                             values=["Portrait (P)", "Landscape (L)"],
                             state="readonly",
                             font=("Segoe UI", 9),
                             style='TCombobox')
    orient_menu.pack(fill="x", pady=5)

    def set_orientation_from_menu(*args):
        # Ekstrak nilai P atau L dari pilihan
        selected = orient_var.get()
        value = "P" if "Portrait" in selected else "L"
        set_orientation(value)

    orient_var.trace("w", set_orientation_from_menu)

    # Frame untuk ukuran kertas (tetap sama)
    paper_frame = tk.Frame(settings_container, bg=DARK_BG)
    paper_frame.pack(side="left", padx=10, fill="x", expand=True)

    ttk.Label(paper_frame, text="Paper Size:", font=("Segoe UI", 9)).pack(anchor="w")

    paper_var = tk.StringVar(value=paper_size)
    paper_menu = ttk.Combobox(paper_frame,
                            textvariable=paper_var,
                            values=["A4", "Letter", "Legal"],
                            state="readonly",
                            font=("Segoe UI", 9),
                            style='TCombobox')
    paper_menu.pack(fill="x", pady=5)
    paper_menu.bind("<<ComboboxSelected>>", lambda e: set_paper_size(paper_var.get()))

    # Status bar
    status_frame = tk.Frame(bg=DARK_BG)
    status_frame.pack(fill="y", pady=(0,45))

    status_label = ttk.Label(status_frame, text="Ready", font=("Segoe UI", 13), foreground=DARK_FG, anchor="center")
    status_label.pack(fill="x")

    update_file_lists()

    root.mainloop()

if __name__ == "__main__":
    create_gui()
