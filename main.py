import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
from database import create_tables, connect
from PIL import Image, ImageTk
import os
import sys
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from datetime import datetime
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors

def resource_path(relative_path):
    """Get the correct file path in development and PyInstaller EXE."""
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, relative_path)
    
# Create tables if not exist
create_tables()

# Ensure Images Folder Exists
if not os.path.exists("images"):
    os.makedirs("images")


# -------- Functions --------


def open_add_customer():
    clear_content()

    # Main container
    main_frame = ttk.Frame(content_frame, padding=15)
    main_frame.pack(fill="both", expand=True)

    ttk.Label(
        main_frame,
        text="Customer Management",
        font=("Segoe UI", 16, "bold")
    ).pack(pady=(0, 12))

    # Shared variables
    photo_path = tk.StringVar()
    selected_customer_id = [None]

    # ================= CUSTOMER FORM =================

    form_frame = ttk.LabelFrame(
        main_frame,
        text="Customer Information",
        padding=12
    )
    form_frame.pack(fill="x", pady=5)

    # Form layout
    form_frame.columnconfigure(1, weight=1)
    form_frame.columnconfigure(3, weight=1)

    ttk.Label(form_frame, text="Customer Name").grid(
        row=0, column=0, padx=5, pady=5, sticky="e"
    )
    name_entry = ttk.Entry(
        form_frame, font=("Nirmala UI", 10), width=25
    )
    name_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

    ttk.Label(form_frame, text="Phone").grid(
        row=0, column=2, padx=5, pady=5, sticky="e"
    )
    phone_entry = ttk.Entry(form_frame, width=25)
    phone_entry.grid(row=0, column=3, padx=5, pady=5, sticky="ew")

    ttk.Label(form_frame, text="Address").grid(
        row=1, column=0, padx=5, pady=5, sticky="e"
    )
    address_entry = ttk.Entry(form_frame, width=25)
    address_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

    ttk.Label(form_frame, text="Existing Due").grid(
        row=1, column=2, padx=5, pady=5, sticky="e"
    )
    existing_due_entry = ttk.Entry(form_frame, width=25)
    existing_due_entry.grid(row=1, column=3, padx=5, pady=5, sticky="ew")
    existing_due_entry.insert(0, "0")

    # Photo preview
    photo_label = ttk.Label(
        form_frame,
        text="No Photo Selected",
        width=18,
        anchor="center"
    )
    photo_label.grid(row=2, column=0, rowspan=2, padx=10, pady=5)

    def show_photo(path):
        if path and os.path.exists(path):
            try:
                img = Image.open(path)
                img.thumbnail((90, 90))
                img_tk = ImageTk.PhotoImage(img)

                photo_label.config(image=img_tk, text="")
                photo_label.image = img_tk
            except Exception:
                photo_label.config(image="", text="Photo unavailable")
                photo_label.image = None
        else:
            photo_label.config(image="", text="No Photo Selected")
            photo_label.image = None

    def choose_photo():
        file_path = filedialog.askopenfilename(
            filetypes=[("Image Files", "*.png *.jpg *.jpeg")]
        )

        if file_path:
            photo_path.set(file_path)
            show_photo(file_path)

    ttk.Button(
        form_frame,
        text="Choose Photo",
        command=choose_photo
    ).grid(row=2, column=1, padx=5, pady=5, sticky="w")

    # ================= CUSTOMER LIST =================

    list_frame = ttk.LabelFrame(
        main_frame,
        text="Customer List",
        padding=10
    )
    list_frame.pack(fill="both", expand=True, pady=10)

    # ================= CUSTOMER SEARCH =================

    search_frame = ttk.Frame(list_frame)
    search_frame.pack(fill="x", pady=(0, 8))

    ttk.Label(
        search_frame,
        text="Search Customer:"
    ).pack(side="left", padx=(0, 8))

    search_var = tk.StringVar()

    search_entry = ttk.Entry(
        search_frame,
        textvariable=search_var,
        font=("Segoe UI", 10),
        width=35
    )
    search_entry.pack(side="left", padx=5)

    ttk.Button(
        search_frame,
        text="Clear Search",
        command=lambda: search_var.set("")
    ).pack(side="left", padx=5)

    customer_count_label = ttk.Label(
        search_frame,
        text=""
    )
    customer_count_label.pack(side="right", padx=5)

    columns = ("id", "name", "phone", "address", "due")

    customer_tree = ttk.Treeview(
        list_frame,
        columns=columns,
        show="headings",
        height=10
    )

    customer_tree.heading("id", text="ID")
    customer_tree.heading("name", text="Customer Name")
    customer_tree.heading("phone", text="Phone")
    customer_tree.heading("address", text="Address")
    customer_tree.heading("due", text="Existing Due")

    customer_tree.column("id", width=50, anchor="center")
    customer_tree.column("name", width=180)
    customer_tree.column("phone", width=120)
    customer_tree.column("address", width=250)
    customer_tree.column("due", width=110, anchor="e")

    scrollbar = ttk.Scrollbar(
        list_frame,
        orient="vertical",
        command=customer_tree.yview
    )
    customer_tree.configure(yscrollcommand=scrollbar.set)

    customer_tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # ================= REFRESH CUSTOMER LIST =================

    def refresh_customer_list():

        search_text = search_var.get().strip().lower()

        for item in customer_tree.get_children():
            customer_tree.delete(item)

        with connect() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, name, phone, address, existing_due
                FROM customers
                ORDER BY id DESC
            """)

            customers = cursor.fetchall()

        visible_count = 0

        for customer in customers:

            customer_id = str(customer[0])
            name = str(customer[1] or "")
            phone = str(customer[2] or "")
            address = str(customer[3] or "")
            due = float(customer[4] or 0)

            # Search across ID, name, phone and address
            searchable_text = (
                f"{customer_id} {name} {phone} {address}"
            ).lower()

            if search_text and search_text not in searchable_text:
                continue

            customer_tree.insert(
                "",
                "end",
                iid=customer_id,
                values=(
                    customer_id,
                    name,
                    phone,
                    address,
                    f"{due:.2f}"
                )
            )

            visible_count += 1

        customer_count_label.config(
            text=f"Showing {visible_count} of {len(customers)} customers"
        )

    # ================= CLEAR FORM =================

    def clear_form():
        selected_customer_id[0] = None

        name_entry.delete(0, tk.END)
        phone_entry.delete(0, tk.END)
        address_entry.delete(0, tk.END)

        existing_due_entry.delete(0, tk.END)
        existing_due_entry.insert(0, "0")

        photo_path.set("")
        show_photo(None)

        save_btn.config(text="Save Customer")

        for item in customer_tree.selection():
            customer_tree.selection_remove(item)

    # ================= LOAD CUSTOMER FOR EDIT =================

    def edit_customer():
        selection = customer_tree.selection()

        if not selection:
            messagebox.showwarning(
                "Select Customer",
                "Please select a customer from the list."
            )
            return

        customer_id = int(selection[0])

        with connect() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, name, phone, address, photo_path, existing_due
                FROM customers
                WHERE id = ?
            """, (customer_id,))

            customer = cursor.fetchone()

        if not customer:
            messagebox.showerror("Error", "Customer not found.")
            return

        selected_customer_id[0] = customer[0]

        name_entry.delete(0, tk.END)
        name_entry.insert(0, customer[1] or "")

        phone_entry.delete(0, tk.END)
        phone_entry.insert(0, customer[2] or "")

        address_entry.delete(0, tk.END)
        address_entry.insert(0, customer[3] or "")

        existing_due_entry.delete(0, tk.END)
        existing_due_entry.insert(0, str(customer[5] or 0))

        photo_path.set(customer[4] or "")
        show_photo(customer[4])

        save_btn.config(text="Update Customer")

        name_entry.focus_set()

    customer_tree.bind(
        "<Double-1>",
        lambda event: edit_customer()
    )

    # ================= SAVE / UPDATE CUSTOMER =================

    def save_customer():
        name = name_entry.get().strip()
        phone = phone_entry.get().strip()
        address = address_entry.get().strip()
        photo = photo_path.get()

        existing_due_text = existing_due_entry.get().strip()

        try:
            existing_due = (
                float(existing_due_text) if existing_due_text else 0
            )

            if existing_due < 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Error",
                "Existing due must be a non-negative number."
            )
            return

        if not name:
            messagebox.showerror(
                "Error",
                "Customer name required."
            )
            return

        try:
            with connect() as conn:
                cursor = conn.cursor()

                if selected_customer_id[0] is None:

                    cursor.execute("""
                        INSERT INTO customers
                        (name, phone, address, photo_path, existing_due)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        name, phone, address, photo, existing_due
                    ))

                    message = "Customer Added Successfully!"

                else:

                    cursor.execute("""
                        UPDATE customers
                        SET name = ?,
                            phone = ?,
                            address = ?,
                            photo_path = ?,
                            existing_due = ?
                        WHERE id = ?
                    """, (
                        name,
                        phone,
                        address,
                        photo,
                        existing_due,
                        selected_customer_id[0]
                    ))

                    message = "Customer Updated Successfully!"

                conn.commit()

            messagebox.showinfo("Success", message)

            refresh_customer_list()
            clear_form()

        except Exception as e:
            messagebox.showerror(
                "Database Error",
                f"Could not save customer:\n{e}"
            )

    # ================= BUTTONS =================

    button_frame = ttk.Frame(form_frame)
    button_frame.grid(
        row=3, column=1, columnspan=3, pady=10, sticky="w"
    )

    save_btn = ttk.Button(
        button_frame,
        text="Save Customer",
        command=save_customer,
        width=18
    )
    save_btn.pack(side="left", padx=5)

    ttk.Button(
        button_frame,
        text="Edit Selected",
        command=edit_customer,
        width=16
    ).pack(side="left", padx=5)

    ttk.Button(
        button_frame,
        text="Clear",
        command=clear_form,
        width=12
    ).pack(side="left", padx=5)

    ttk.Button(
        button_frame,
        text="Refresh List",
        command=refresh_customer_list,
        width=14
    ).pack(side="left", padx=5)

    # Live search binding
    search_var.trace_add(
        "write",
        lambda *args: refresh_customer_list()
    )

    # Initial customer list
    refresh_customer_list()

# open_add_product
def open_add_product():
    clear_content()

    # Outer container (center everything)
    frame = ttk.Frame(content_frame)
    frame.pack(fill="both", expand=True)

    # Center inner frame using place
    center_frame = ttk.Frame(frame)
    center_frame.place(relx=0.5, rely=0.2, anchor="center")

    ttk.Label(center_frame, text="Add New product",
              font=("Segoe UI", 14, "bold")).pack(pady=10)

    # Border frame (tight to content)
    Product_frame = ttk.Frame(center_frame, padding=15,
                               relief="ridge", borderwidth=2)
    Product_frame.pack()

    # Make columns expand evenly
    Product_frame.columnconfigure(0, weight=1)
    Product_frame.columnconfigure(1, weight=2)

    # -------- Form Fields --------
    ttk.Label(Product_frame, text="Product Name (with unit)").grid(
        row=0, column=0, sticky="e", padx=5, pady=5)
    name_entry = ttk.Entry(Product_frame, width=25)
    name_entry.grid(row=0, column=1, padx=5, pady=5)


    ttk.Label(Product_frame, text="Category").grid(
        row=1, column=0, sticky="e", padx=5, pady=5)
    category_entry = ttk.Entry(Product_frame, width=25)
    category_entry.grid(row=1, column=1, padx=5, pady=5)

    ttk.Label(Product_frame, text="Low Stock Limit").grid(
        row=2, column=0, sticky="e", padx=5, pady=5)
    low_stock_entry = ttk.Entry(Product_frame, width=25)
    low_stock_entry.grid(row=2, column=1, padx=5, pady=5)

    def save_product():
        name = name_entry.get()
        category = category_entry.get()       
        low_stock_limit = low_stock_entry.get()

        if name == "":
            messagebox.showerror("Error", "Product name is required")
            return

        try:            
            low_stock_limit = int(low_stock_limit)
        except:
            messagebox.showerror("Error", "Low stock limit must be numbers")
            return

        with connect() as conn:
            cursor = conn.cursor()

            cursor.execute("""
            INSERT INTO products 
                (name, category, low_stock_limit)
                VALUES (?, ?,  ?)
                """, (name, category, low_stock_limit))


            conn.commit()

        messagebox.showinfo("Success", "Product Added Successfully")

        name_entry.delete(0, tk.END)
        category_entry.delete(0, tk.END)       
        low_stock_entry.delete(0, tk.END)

    ttk.Button(Product_frame, text="Save Product",
               command=save_product).grid(
        row=3, column=0, columnspan=2, pady=10)

# open_add_supplier
def open_add_supplier():
    clear_content()

    # Outer container (center everything)
    frame = ttk.Frame(content_frame)
    frame.pack(fill="both", expand=True)

    # Center inner frame using place
    center_frame = ttk.Frame(frame)
    center_frame.place(relx=0.5, rely=0.2, anchor="center")

    ttk.Label(center_frame, text="Add Supplier",
              font=("Segoe UI", 14, "bold")).pack(pady=10)

    # Border frame (tight to content)
    supplier_frame = ttk.Frame(center_frame, padding=15,
                               relief="ridge", borderwidth=2)
    supplier_frame.pack()

    # Make columns expand evenly
    supplier_frame.columnconfigure(0, weight=1)
    supplier_frame.columnconfigure(1, weight=2)

    # -------- Form Fields --------
    ttk.Label(supplier_frame, text="Supplier Name").grid(
        row=0, column=0, sticky="e", padx=5, pady=5)
    name_entry = ttk.Entry(supplier_frame, width=25)
    name_entry.grid(row=0, column=1, padx=5, pady=5)

    ttk.Label(supplier_frame, text="Phone").grid(
        row=1, column=0, sticky="e", padx=5, pady=5)
    phone_entry = ttk.Entry(supplier_frame, width=25)
    phone_entry.grid(row=1, column=1, padx=5, pady=5)

    ttk.Label(supplier_frame, text="Address").grid(
        row=2, column=0, sticky="e", padx=5, pady=5)
    address_entry = ttk.Entry(supplier_frame, width=25)
    address_entry.grid(row=2, column=1, padx=5, pady=5)

    # ---------- Save Supplier ----------
    def save_supplier():
        name = name_entry.get()
        phone = phone_entry.get()
        address = address_entry.get()

        if name == "":
            messagebox.showerror("Error", "Supplier name required")
            return

        with connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO suppliers
                (supplier_name, address, phone)
                VALUES (?, ?, ?)
            """, (name, address, phone))
            conn.commit()

        messagebox.showinfo("Success", "Supplier Added")

        name_entry.delete(0, tk.END)
        phone_entry.delete(0, tk.END)       
        address_entry.delete(0, tk.END)

    ttk.Button(supplier_frame, text="Save Supplier",
               command=save_supplier).grid(
        row=3, column=0, columnspan=2, pady=10)

 
    def get_previous_due(customer_id):
        with connect() as conn:
            cursor = conn.cursor()

            # Opening balance
            cursor.execute("""
                SELECT COALESCE(existing_due, 0)
                FROM customers
                WHERE id = ?
            """, (customer_id,))

            row = cursor.fetchone()
            opening_due = row[0] if row else 0

            # Total sales
            cursor.execute("""
                SELECT IFNULL(SUM(td.amount), 0)
                FROM transaction_detail td
                JOIN transaction_master tm
                    ON td.transaction_master_id = tm.id
                WHERE tm.customer_id = ? AND tm.in_out = 2
            """, (customer_id,))
            total_sales = cursor.fetchone()[0]

            # Total customer returns
            cursor.execute("""
                SELECT IFNULL(SUM(td.amount), 0)
                FROM transaction_detail td
                JOIN transaction_master tm
                    ON td.transaction_master_id = tm.id
                WHERE tm.customer_id = ? AND tm.in_out = 3
            """, (customer_id,))
            total_returns = cursor.fetchone()[0]

            # Total payments
            cursor.execute("""
                SELECT IFNULL(SUM(deposit_amount), 0)
                FROM payments
                WHERE customer_id = ?
            """, (customer_id,))
            total_paid = cursor.fetchone()[0]

            return opening_due + total_sales - total_returns - total_paid

def get_previous_due(customer_id):
    with connect() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COALESCE(existing_due, 0)
            FROM customers
            WHERE id = ?
        """, (customer_id,))

        row = cursor.fetchone()
        opening_due = row[0] if row else 0

        cursor.execute("""
            SELECT IFNULL(SUM(td.amount), 0)
            FROM transaction_detail td
            JOIN transaction_master tm
                ON td.transaction_master_id = tm.id
            WHERE tm.customer_id = ? AND tm.in_out = 2
        """, (customer_id,))

        total_sales = cursor.fetchone()[0]

        cursor.execute("""
            SELECT IFNULL(SUM(td.amount), 0)
            FROM transaction_detail td
            JOIN transaction_master tm
                ON td.transaction_master_id = tm.id
            WHERE tm.customer_id = ? AND tm.in_out = 3
        """, (customer_id,))

        total_returns = cursor.fetchone()[0]

        cursor.execute("""
            SELECT IFNULL(SUM(deposit_amount), 0)
            FROM payments
            WHERE customer_id = ?
        """, (customer_id,))

        total_paid = cursor.fetchone()[0]

        return opening_due + total_sales - total_returns - total_paid

# open_sales_entry
def open_sales_entry():

    clear_content()

    main = ttk.Frame(content_frame, padding=3)
    main.pack(fill="both", expand=True)

    due_var = tk.StringVar(value="0")
    total_var = tk.StringVar(value="0")
    grand_total_var = tk.StringVar(value="0")
    final_due_var = tk.StringVar(value="0")

    # ---------- 👤 TOP SECTION (Customer + Photo) ----------

    top = ttk.Frame(main, padding=10, relief="ridge", borderwidth=2)
    top.pack(fill="x", padx=10, pady=5)

    ttk.Label(top, text="Customer").grid(row=0, column=0, sticky="w")

    # Customer combo
    customer_combo = ttk.Combobox(top, width=30)
    customer_combo.grid(row=0, column=1, padx=10, sticky="w")    

    # Address
    ttk.Label(top, text="Address").grid(
        row=0, column=2, sticky="w", padx=5, pady=5
    )

    address_var = tk.StringVar(value="")

    ttk.Label(
        top,
        textvariable=address_var
    ).grid(
        row=0, column=3,
        columnspan=3,
        sticky="w",
        padx=10,
        pady=5
    )


    # Phone
    ttk.Label(top, text="Phone").grid(
        row=1, column=0, sticky="w", padx=5, pady=5
    )

    phone_var = tk.StringVar(value="")

    ttk.Label(
        top,
        textvariable=phone_var
    ).grid(
        row=1, column=1,
        sticky="w",
        padx=10,
        pady=5
    )
   
    ttk.Label(
        top,
        text="Previous Due"
    ).grid(
        row=1,
        column=2,
        sticky="w",
        padx=5,
        pady=5
    )

    ttk.Label(
        top,
        textvariable=due_var,
        font=("Segoe UI", 11, "bold")
    ).grid(
        row=1,
        column=3,
        sticky="w",
        padx=10,
        pady=5
    )

    photo_label = ttk.Label(
        top,
        text="No Image",
        width=15
    )

    photo_label.grid(
        row=0,
        column=6,
        rowspan=3,
        padx=20,
        pady=5
    )

    # Load customers
    with connect() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, phone, address, photo_path
            FROM customers
            ORDER BY id
        """)

        customers = cursor.fetchall()

    customer_map = {
        f'{c["id"]} - {c["name"]}': {
            "id": c["id"],
            "name": c["name"],
            "phone": c["phone"],
            "address": c["address"],
            "photo_path": c["photo_path"]
        }
        for c in customers
    }

    customer_combo["values"] = list(customer_map.keys())


    def on_customer_select(event):

        name = customer_combo.get()

        if name not in customer_map:
            return

        customer = customer_map[name]

        cid = customer["id"]

        # ---------- Phone ----------
        phone_var.set(customer["phone"] or "")

        # ---------- Address ----------
        address_var.set(customer["address"] or "")

        # ---------- Previous Due ----------
        due = get_previous_due(cid)
        due_var.set(str(due))

        update_grand_total()

        # ---------- Customer Photo ----------
        photo_path = customer["photo_path"]

        if photo_path and os.path.exists(photo_path):

            try:
                img = Image.open(photo_path)
                img = img.resize((80, 80))
                img_tk = ImageTk.PhotoImage(img)

                photo_label.config(
                    image=img_tk,
                    text=""
                )

                photo_label.image = img_tk

            except Exception:
                photo_label.config(
                    image="",
                    text="Image Error"
                )

        else:
            photo_label.config(
                image="",
                text="No Image"
            )

            photo_label.image = None


    customer_combo.bind("<<ComboboxSelected>>", on_customer_select)


    # ---------- 📦 PRODUCT SECTION ----------

    # Add Item 
    def add_item():
        product = product_combo.get()
        qty = qty_entry.get()
        price = price_entry.get()

        if product == "" or qty == "" or price == "":
            messagebox.showerror("Error", "Fill all fields")
            return

        qty = int(qty)
        price = float(price)
        amount = qty * price

        tree.insert("", "end", values=(product, qty, price, amount))

        items.append({
            "product_id": product_map[product],
            "qty": qty,
            "price": price,
            "amount": amount
        })

       

        # clear fields
        qty_entry.delete(0, tk.END)
        price_entry.delete(0, tk.END)
        product_combo.set("")

        update_total()
        update_grand_total()
    
    # Remove Selected Item 
    def remove_item():
        selected = tree.selection()

        if not selected:
            messagebox.showerror("Error", "Select item to remove")
            return

        index = tree.index(selected[0])

        tree.delete(selected[0])
        items.pop(index)

        update_total()
        update_grand_total()

    # ---------- Layout ----------

    middle = ttk.Frame(main)
    middle.pack(fill="x", padx=15, pady=10)

    ttk.Label(middle, text="Product").grid(row=0, column=0)
    product_combo = ttk.Combobox(middle, width=30)
    product_combo.grid(row=0, column=1, padx=5)

    ttk.Label(middle, text="Qty").grid(row=0, column=2)
    qty_entry = ttk.Entry(middle)
    qty_entry.grid(row=0, column=3, padx=5)

    ttk.Label(middle, text="Price").grid(row=0, column=4, padx=5)
    price_entry = ttk.Entry(middle)
    price_entry.grid(row=0, column=5, padx=5)

    ttk.Button(middle, text="Add",
            command=add_item).grid(row=0, column=6, padx=5)

    ttk.Button(middle, text="Remove",
            command=remove_item).grid(row=0, column=7, padx=5)

        
    # Load Products
    with connect() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM products")
        products = cursor.fetchall()

    product_map = {p["name"]: p["id"] for p in products}
    product_combo["values"] = list(product_map.keys())


    # ------------📊 TABLE SECTION--------------------

    tree_frame = ttk.Frame(main)
    tree_frame.pack(fill="both", expand=True, padx=15)

    columns = ("Product", "Qty", "Price", "Amount")
    tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
    tree.pack(in_=tree_frame, fill="both", expand=True)
    
    for col in columns:
        tree.heading(col, text=col)

    tree.grid(row=5, column=0, columnspan=4, pady=10)    

    items = []  # store items before saving


    #-------------💰 SUMMARY PANEL-----------------------------

    summary_frame = ttk.Frame(main)
    summary_frame.pack(fill="x", pady=5)
    summary_frame.place(relx=0.8, rely=0.79, anchor="center")

    ttk.Label(summary_frame, text="Total").grid(row=0, column=0)
    ttk.Label(summary_frame, textvariable=total_var).grid(row=0, column=1)

    ttk.Label(summary_frame, text="Previous Due").grid(row=1, column=0)
    ttk.Label(summary_frame, textvariable=due_var).grid(row=1, column=1)

    ttk.Label(summary_frame, text="Grand Total").grid(row=2, column=0)
    ttk.Label(summary_frame, textvariable=grand_total_var).grid(row=2, column=1)

    ttk.Label(summary_frame, text="Paid").grid(row=3, column=0)
    paid_entry = ttk.Entry(summary_frame, foreground="green", font=("Segoe UI", 12, "bold"), width=18, justify="center")
    paid_entry.grid(in_=summary_frame, row=3, column=1)    
    paid_entry.bind("<KeyRelease>", lambda e: update_grand_total())

    ttk.Label(summary_frame, text="Final Due").grid(row=4, column=0)
    # ttk.Label(summary_frame, textvariable=final_due_var, foreground="red", font=("Segoe UI", 12, "bold")).grid(row=4, column=1)      
    final_due_label = ttk.Label(
        summary_frame,
        textvariable=final_due_var,
        font=("Segoe UI", 12, "bold")
    )
    final_due_label.grid(row=4, column=1)


    def update_total():
        total = sum(item["amount"] for item in items)
        total_var.set(str(total))

   
    def update_grand_total():
        try:
            total = float(total_var.get())
            previous_due = float(due_var.get())
            paid = float(paid_entry.get()) if paid_entry.get() else 0.0
        except:
            return

        grand_total = total + previous_due
        final_due = grand_total - paid

        grand_total_var.set(str(grand_total))
        final_due_var.set(str(final_due))

        # 🔥 Color logic
        if final_due <= 0:
            final_due_label.config(foreground="green")
        else:
            final_due_label.config(foreground="red")

    def clear_form():
        customer_combo.set("")
        product_combo.set("")
        qty_entry.delete(0, tk.END)
        price_entry.delete(0, tk.END)
        paid_entry.delete(0, tk.END)

        due_var.set("0")
        total_var.set("0")
        grand_total_var.set("0")
        final_due_var.set("0")

        # Clear table
        for row in tree.get_children():
            tree.delete(row)

        items.clear()

        # Reset photo
        photo_label.config(image="", text="No Image")
   
    # Save Invoice 
    def save_invoice():
        customer_name = customer_combo.get()
        paid_amount = paid_entry.get()

        if customer_name == "":
            messagebox.showerror("Error", "Select customer")
            return

        if len(items) == 0:
            messagebox.showerror("Error", "No items added")
            return

        try:
            paid_amount = float(paid_amount) if paid_amount else 0
        except:
            messagebox.showerror("Error", "Invalid paid amount")
            return

        # customer_id = customer_map[customer_name]
        customer_id = customer_map[customer_name]["id"]

        previous_due = get_previous_due(customer_id)

        current_total = sum(item["amount"] for item in items)

        new_due = previous_due + current_total - paid_amount

        with connect() as conn:
            cursor = conn.cursor()

            try:
                # 🔹 CHECK STOCK FIRST
                for item in items:
                    check_stock(cursor, item["product_id"], item["qty"])

                # 🔹 Insert transaction_master (2 = SALE)
                cursor.execute("""
                    INSERT INTO transaction_master (customer_id, in_out)
                    VALUES (?, ?)
                """, (customer_id, 2))

                transaction_id = cursor.lastrowid

                # Insert items
                for item in items:                
                    cursor.execute("""
                        INSERT INTO transaction_detail
                        (transaction_master_id, product_id, quantity, unit_price, amount, in_out)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        transaction_id,
                        item["product_id"],
                        item["qty"],
                        item["price"],
                        item["amount"],
                        2
                    ))

                # 🔹 REDUCE STOCK 
                for item in items:
                    reduce_stock(cursor, item["product_id"], item["qty"])

                # Insert payment
                cursor.execute("""
                    INSERT INTO payments
                    (transaction_master_id, customer_id, deposit_amount, due_amount)
                    VALUES (?, ?, ?, ?)
                """, (
                    transaction_id,
                    customer_id,
                    paid_amount,
                    new_due
                ))

                conn.commit()

            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", str(e))
                return

        messagebox.showinfo(
            "Success",
            f"Saved!\nPrevious Due: {previous_due}\nNew Due: {new_due}"
        )

        # clear_form()        

    ttk.Button(summary_frame, text="Save Invoice", command=save_invoice, width=25).grid(row=5, column=1, pady=10)
    
    
    # print invoice
    from datetime import datetime
    import webbrowser



    def print_invoice_html():

        customer = customer_combo.get()
        date_now = datetime.now().strftime("%d-%m-%Y %I:%M %p")       

        # 🧾 Invoice Number (timestamp based)
        invoice_no = datetime.now().strftime("INV%Y%m%d%H%M%S")

        # 🧾 Get customer address
        with connect() as conn:
            cursor = conn.cursor()
            # cursor.execute(
            #     "SELECT address FROM customers WHERE id=?",
            #     (customer_map[customer],)
            # )
            # row = cursor.fetchone()
            # customer_address = row["address"] if row else ""

            # Get selected customer information
            customer_info = customer_map[customer]

            customer_id = customer_info["id"]
            customer_phone = customer_info["phone"] or ""
            customer_address = customer_info["address"] or ""

        logo_path = resource_path("logo.png").replace(os.sep, "/")

        html = f"""
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    width: 300px;
                    margin: auto;
                }}

                .center {{ text-align: center; }}
                .right {{ text-align: right; }}
                .row {{
                    display: flex;
                    justify-content: space-between;
                    font-size: 12px;
                }}

                .title {{
                    font-weight: bold;
                    font-size: 18px;
                }}

                .small {{
                    font-size: 12px;
                }}

                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-top: 10px;
                }}

                th, td {{
                    border-bottom: 1px dashed black;
                    padding: 4px;
                    font-size: 12px;
                }}

                .summary td {{
                    border: none;
                }}

                .print-btn {{
                    margin-top: 15px;
                    width: 100%;
                    padding: 8px;
                    font-size: 14px;
                    cursor: pointer;
                }}

                @media print {{
                    .print-btn {{ display: none; }}
                }}
            </style>
        </head>

        <body>

            <!-- LOGO -->
            <div class="center" style="margin-bottom: 5px;">
                <img src="file:///{logo_path}" class="logo"
                    alt="কৃষি বিতান"
                    style="width: 65px; height: auto; object-fit: contain;">                
            </div>

            <!-- TITLE -->

            <div class="center small">বিসমিল্লাহির রহমানির রহিম</div>
            <div class="center title">কৃষি বিতান</div>
            <div class="center small">দাড়াইল দিঘী মোড়, দিনাজপুর সদর, দিনাজপুর।</div>
            <div class="center small">সার, বালাই নাশক,বীজ ও যাবতীয় কৃষিপণ্য বিক্রেতা।</div>

            <!-- OWNER + PHONE -->
            <div class="row">
                <div>প্রোঃ মোঃ মোর্শেদ হারিসুল আলম</div>
                <div>ফোন: ০১৭১৭২৯০০১৯</div>
            </div>

            <hr>

            <!-- INVOICE INFO -->
            <div class="row">
                <div>Invoice: {invoice_no}</div>
                <div class="right">{date_bn}</div>
            </div>

            <div>গ্রাহক: {customer}</div>
            <div class="small">মোবাইল: {customer_phone}</div>
            <div class="small">ঠিকানা: {customer_address}</div>

            <!-- ITEMS -->
            <table>
                <tr>
                    <th>পণ্যের বিবরণ</th>
                    <th>পরিমাণ</th>
                    <th class="right">দর</th>
                    <th class="right">টাকা</th>
                </tr>                
        """

        for item in items:
            name = [k for k, v in product_map.items() if v == item["product_id"]][0]

            html += f"""
                <tr>
                    <td>{name}</td>
                    <td>{bangla_number(item['qty'])}</td>
                    <td class="right">{bangla_number(item['price'])}</td>
                    <td class="right">{bangla_number(item['amount'])}</td>
                </tr>
            """

        html += f"""
            </table>

            <hr>

            <!-- SUMMARY -->
            <table class="summary">
               
                <tr>
                    <td>মোট</td>
                    <td class="right">{bangla_number(total_var.get())}</td>
                </tr>

                <tr>
                    <td>পূর্বের বকেয়া</td>
                    <td class="right">{bangla_number(due_var.get())}</td>
                </tr>

                <tr>
                    <td><b>সর্বমোট</b></td>
                    <td class="right"><b>{bangla_number(grand_total_var.get())}</b></td>
                </tr>

                <tr>
                    <td>জমা</td>                    
                    <td class="right">{bangla_number(f"{float(paid_entry.get() or 0):.1f}")}</td>
                </tr>

                <tr>
                    <td><b>বর্তমান বকেয়া</b></td>
                    <td class="right"><b>{bangla_number(final_due_var.get())}</b></td>
                </tr>
            </table>

            <hr>

            <div class="center small">ধন্যবাদ! আবার আসবেন।</div>

            <!-- PRINT BUTTON -->
            <button class="print-btn" onclick="window.print()">🖨️ Print</button>

        </body>
        </html>
        """

        with open("invoice.html", "w", encoding="utf-8") as f:
            f.write(html)

        webbrowser.open("invoice.html")


    ttk.Button(summary_frame, text="📄 Print Invoice",
                command=print_invoice_html).grid(row=5, column=2, padx=10)


def check_stock(cursor, product_id, qty):
    cursor.execute("""
        SELECT IFNULL(SUM(in_stock), 0)
        FROM transaction_detail
        WHERE product_id = ?
          AND in_stock > 0
          AND in_out IN (1, 3)
    """, (product_id,))

    available = cursor.fetchone()[0]

    if available < qty:
        raise Exception(
            f"Not enough stock! Available: {available}"
        )


def reduce_stock(cursor, product_id, sale_qty):

    # Get available stock using FIFO
    cursor.execute("""
        SELECT id, in_stock
        FROM transaction_detail
        WHERE product_id = ?
          AND in_stock > 0
          AND in_out IN (1, 3)
        ORDER BY id ASC
    """, (product_id,))

    batches = cursor.fetchall()

    remaining = sale_qty

    for batch in batches:
        batch_id = batch["id"]
        available = batch["in_stock"]

        if remaining <= 0:
            break

        if available >= remaining:
            new_stock = available - remaining

            cursor.execute("""
                UPDATE transaction_detail
                SET in_stock = ?,
                    is_empty = CASE WHEN ? = 0 THEN 1 ELSE 0 END
                WHERE id = ?
            """, (new_stock, new_stock, batch_id))

            remaining = 0

        else:
            cursor.execute("""
                UPDATE transaction_detail
                SET in_stock = 0, is_empty = 1
                WHERE id = ?
            """, (batch_id,))

            remaining -= available

    if remaining > 0:
        raise Exception("Not enough stock!")


# open_stock_in
def open_stock_in():

    clear_content()

    main = ttk.Frame(content_frame, padding=15)
    main.pack(fill="both", expand=True)

    # ---------- VARIABLES ----------

    transaction_type_var = tk.StringVar(value="Supplier Purchase")

    due_var = tk.StringVar(value="0")
    total_var = tk.StringVar(value="0")
    grand_total_var = tk.StringVar(value="0")
    final_due_var = tk.StringVar(value="0")

    balance_title_var = tk.StringVar(value="Final Due")

    items = []

    # ---------- TOP SECTION ----------

    top = ttk.Frame(main, padding=10, relief="ridge", borderwidth=2)
    top.pack(fill="x", padx=10, pady=5)

    ttk.Label(top, text="Transaction Type").grid(
        row=0, column=0, sticky="w", padx=5, pady=5
    )

    type_combo = ttk.Combobox(
        top,
        textvariable=transaction_type_var,
        values=("Supplier Purchase", "Customer Return"),
        state="readonly",
        width=25
    )
    type_combo.grid(row=0, column=1, padx=10, sticky="w")

    # Supplier widgets
    supplier_label = ttk.Label(top, text="Supplier")
    supplier_combo = ttk.Combobox(top, width=40, state="readonly")

    previous_due_label = ttk.Label(top, text="Previous Due")
    previous_due_value = ttk.Label(top, textvariable=due_var)

    # Customer widgets
    customer_label = ttk.Label(top, text="Customer")
    customer_combo = ttk.Combobox(top, width=40, state="readonly")

    # Load suppliers
    with connect() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, supplier_name
            FROM suppliers
            ORDER BY supplier_name
        """)
        suppliers = cursor.fetchall()

    supplier_map = {
        c["supplier_name"]: c["id"] for c in suppliers
    }

    supplier_combo["values"] = list(supplier_map.keys())

    # Load customers
    with connect() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, name, address
            FROM customers
            ORDER BY id
        """)
        customers = cursor.fetchall()

    customer_map = {}

    for c in customers:
        display_name = (
            f'{c["id"]} - {c["name"]} ({c["address"] or ""})'
        )
        customer_map[display_name] = c["id"]

    customer_combo["values"] = list(customer_map.keys())

    # ---------- SUPPLIER DUE ----------

    def get_supplier_previous_due(supplier_id):

        with connect() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT IFNULL(SUM(td.amount), 0)
                FROM transaction_detail td
                JOIN transaction_master tm
                    ON td.transaction_master_id = tm.id
                WHERE tm.supplier_id = ? AND tm.in_out = 1
            """, (supplier_id,))

            total_purchase = cursor.fetchone()[0]

            cursor.execute("""
                SELECT IFNULL(SUM(deposit_amount), 0)
                FROM payments
                WHERE supplier_id = ?
            """, (supplier_id,))

            total_paid = cursor.fetchone()[0]

            return total_purchase - total_paid

    def on_supplier_select(event=None):

        name = supplier_combo.get()

        if name not in supplier_map:
            return

        supplier_id = supplier_map[name]

        due = get_supplier_previous_due(supplier_id)
        due_var.set(str(due))

        update_grand_total()

    def on_customer_select(event=None):

        name = customer_combo.get()

        if name not in customer_map:
            return

        customer_id = customer_map[name]

        due = get_previous_due(customer_id)
        due_var.set(str(due))

        update_grand_total()

    supplier_combo.bind(
        "<<ComboboxSelected>>", on_supplier_select
    )

    customer_combo.bind(
        "<<ComboboxSelected>>", on_customer_select
    )

    # ---------- PRODUCT SECTION ----------

    middle = ttk.Frame(main)
    middle.pack(fill="x", pady=10)

    ttk.Label(middle, text="Product").grid(row=0, column=0)

    product_combo = ttk.Combobox(middle, width=30, state="readonly")
    product_combo.grid(row=0, column=1, padx=5)

    ttk.Label(middle, text="Qty").grid(row=0, column=2)

    qty_entry = ttk.Entry(middle, width=10)
    qty_entry.grid(row=0, column=3, padx=5)

    ttk.Label(middle, text="Price").grid(row=0, column=4)

    price_entry = ttk.Entry(middle, width=12)
    price_entry.grid(row=0, column=5, padx=5)

    # Load products
    with connect() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, name
            FROM products
            ORDER BY name
        """)
        products = cursor.fetchall()

    product_map = {
        p["name"]: p["id"] for p in products
    }

    product_combo["values"] = list(product_map.keys())

    # ---------- TABLE SECTION ----------

    tree_frame = ttk.Frame(main)
    tree_frame.pack(fill="both", expand=True, pady=10)

    columns = ("Product", "Qty", "Price", "Amount")

    tree = ttk.Treeview(
        tree_frame,
        columns=columns,
        show="headings"
    )

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center")

    tree.pack(fill="both", expand=True)

    # ---------- SUMMARY PANEL ----------

    summary_frame = ttk.Frame(main)
    summary_frame.pack(anchor="e", pady=5)

    ttk.Label(summary_frame, text="Total").grid(
        row=0, column=0, padx=10, pady=3, sticky="e"
    )

    ttk.Label(summary_frame, textvariable=total_var).grid(
        row=0, column=1, padx=10, pady=3
    )

    due_summary_label = ttk.Label(
        summary_frame, text="Previous Due"
    )
    due_summary_label.grid(
        row=1, column=0, padx=10, pady=3, sticky="e"
    )

    due_summary_value = ttk.Label(
        summary_frame, textvariable=due_var
    )
    due_summary_value.grid(
        row=1, column=1, padx=10, pady=3
    )

    grand_total_label = ttk.Label(
        summary_frame, text="Grand Total"
    )
    grand_total_label.grid(
        row=2, column=0, padx=10, pady=3, sticky="e"
    )

    grand_total_value = ttk.Label(
        summary_frame, textvariable=grand_total_var
    )
    grand_total_value.grid(
        row=2, column=1, padx=10, pady=3
    )

    paid_label = ttk.Label(summary_frame, text="Paid")
    paid_label.grid(
        row=3, column=0, padx=10, pady=3, sticky="e"
    )

    paid_entry = ttk.Entry(
        summary_frame,
        foreground="green",
        font=("Segoe UI", 12, "bold"),
        width=18,
        justify="center"
    )
    paid_entry.grid(row=3, column=1, padx=10, pady=3)

    final_due_label = ttk.Label(
        summary_frame,
        textvariable=balance_title_var
    )
    final_due_label.grid(
        row=4, column=0, padx=10, pady=3, sticky="e"
    )

    final_due_value = ttk.Label(
        summary_frame,
        textvariable=final_due_var,
        font=("Segoe UI", 12, "bold")
    )
    final_due_value.grid(
        row=4, column=1, padx=10, pady=3
    )

    # ---------- CALCULATIONS ----------

    def update_total():

        total = sum(item["amount"] for item in items)
        total_var.set(f"{total:.2f}")

    def update_grand_total():

        try:
            total = float(total_var.get())
            previous_due = float(due_var.get())

            if transaction_type_var.get() == "Supplier Purchase":

                paid = (
                    float(paid_entry.get())
                    if paid_entry.get() else 0
                )

                grand_total = total + previous_due
                final_due = grand_total - paid

                grand_total_var.set(f"{grand_total:.2f}")
                final_due_var.set(f"{final_due:.2f}")

                if final_due <= 0:
                    final_due_value.config(foreground="green")
                else:
                    final_due_value.config(foreground="red")

            else:

                # Customer Return
                new_balance = previous_due - total

                grand_total_var.set(f"{new_balance:.2f}")
                final_due_var.set(f"{new_balance:.2f}")

                if new_balance <= 0:
                    final_due_value.config(foreground="green")
                else:
                    final_due_value.config(foreground="red")

        except (ValueError, TypeError):
            return

    paid_entry.bind(
        "<KeyRelease>",
        lambda event: update_grand_total()
    )

    # ---------- ADD ITEM ----------

    def add_item():

        product = product_combo.get()
        qty = qty_entry.get().strip()
        price = price_entry.get().strip()

        if not product or not qty or not price:
            messagebox.showerror("Error", "Fill all fields")
            return

        try:
            qty = int(qty)
            price = float(price)

            if qty <= 0 or price < 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Error",
                "Enter a valid positive quantity and price"
            )
            return

        amount = qty * price

        tree.insert(
            "",
            "end",
            values=(product, qty, f"{price:.2f}", f"{amount:.2f}")
        )

        items.append({
            "product_id": product_map[product],
            "qty": qty,
            "price": price,
            "amount": amount
        })

        qty_entry.delete(0, tk.END)
        price_entry.delete(0, tk.END)
        product_combo.set("")

        update_total()
        update_grand_total()

    # ---------- REMOVE ITEM ----------

    def remove_item():

        selected = tree.selection()

        if not selected:
            messagebox.showerror(
                "Error", "Select item to remove"
            )
            return

        index = tree.index(selected[0])

        tree.delete(selected[0])
        items.pop(index)

        update_total()
        update_grand_total()

    ttk.Button(
        middle,
        text="Add",
        command=add_item
    ).grid(row=0, column=6, padx=5)

    ttk.Button(
        middle,
        text="Remove",
        command=remove_item
    ).grid(row=0, column=7, padx=5)

    # ---------- CLEAR FORM ----------

    def clear_form():

        supplier_combo.set("")
        customer_combo.set("")
        product_combo.set("")

        qty_entry.delete(0, tk.END)
        price_entry.delete(0, tk.END)
        paid_entry.delete(0, tk.END)

        due_var.set("0")
        total_var.set("0")
        grand_total_var.set("0")
        final_due_var.set("0")

        for row in tree.get_children():
            tree.delete(row)

        items.clear()

        update_grand_total()

    # ---------- TRANSACTION TYPE CHANGE ----------

    def on_type_change(event=None):

        # Clear previous transaction data when switching type
        clear_form()

        if transaction_type_var.get() == "Supplier Purchase":

            customer_label.grid_remove()
            customer_combo.grid_remove()

            supplier_label.grid(
                row=1, column=0, sticky="w", padx=5, pady=5
            )
            supplier_combo.grid(
                row=1, column=1, padx=10, sticky="w"
            )

            previous_due_label.grid(
                row=1, column=2, padx=10
            )
            previous_due_value.grid(row=1, column=3)

            due_summary_label.config(text="Previous Due")
            grand_total_label.config(text="Grand Total")
            balance_title_var.set("Final Due")

            paid_label.grid()
            paid_entry.grid()

            due_summary_label.grid()
            due_summary_value.grid()
            grand_total_label.grid()
            grand_total_value.grid()

        else:

            supplier_label.grid_remove()
            supplier_combo.grid_remove()

            previous_due_label.grid_remove()
            previous_due_value.grid_remove()

            customer_label.grid(
                row=1, column=0, sticky="w", padx=5, pady=5
            )
            customer_combo.grid(
                row=1, column=1, padx=10, sticky="w"
            )

            due_summary_label.config(text="Previous Balance")
            grand_total_label.config(text="Balance After Return")
            balance_title_var.set("Final Balance")

            paid_label.grid_remove()
            paid_entry.grid_remove()

        update_grand_total()

    type_combo.bind(
        "<<ComboboxSelected>>", on_type_change
    )

    # ---------- SAVE TRANSACTION ----------

    def save_invoice():

        transaction_type = transaction_type_var.get()

        if len(items) == 0:
            messagebox.showerror("Error", "No items added")
            return

        current_total = sum(
            item["amount"] for item in items
        )

        with connect() as conn:
            cursor = conn.cursor()

            try:

                if transaction_type == "Supplier Purchase":

                    supplier_name = supplier_combo.get()

                    if supplier_name not in supplier_map:
                        messagebox.showerror(
                            "Error", "Select supplier"
                        )
                        return

                    try:
                        paid_amount = (
                            float(paid_entry.get())
                            if paid_entry.get() else 0
                        )

                        if paid_amount < 0:
                            raise ValueError

                    except ValueError:
                        messagebox.showerror(
                            "Error", "Invalid paid amount"
                        )
                        return

                    supplier_id = supplier_map[supplier_name]

                    previous_due = get_supplier_previous_due(
                        supplier_id
                    )

                    new_due = (
                        previous_due + current_total - paid_amount
                    )

                    # Insert Supplier Purchase
                    cursor.execute("""
                        INSERT INTO transaction_master
                            (supplier_id, in_out)
                        VALUES (?, ?)
                    """, (supplier_id, 1))

                    transaction_id = cursor.lastrowid

                    for item in items:
                        cursor.execute("""
                            INSERT INTO transaction_detail
                            (
                                transaction_master_id,
                                product_id,
                                quantity,
                                unit_price,
                                amount,
                                in_stock,
                                is_empty,
                                in_out
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            transaction_id,
                            item["product_id"],
                            item["qty"],
                            item["price"],
                            item["amount"],
                            item["qty"],
                            0,
                            1
                        ))

                    cursor.execute("""
                        INSERT INTO payments
                        (
                            transaction_master_id,
                            supplier_id,
                            deposit_amount,
                            due_amount
                        )
                        VALUES (?, ?, ?, ?)
                    """, (
                        transaction_id,
                        supplier_id,
                        paid_amount,
                        new_due
                    ))

                    success_message = (
                        f"Supplier Purchase Saved!\n"
                        f"Previous Due: {previous_due:.2f}\n"
                        f"New Due: {new_due:.2f}"
                    )

                else:

                    customer_name = customer_combo.get()

                    if customer_name not in customer_map:
                        messagebox.showerror(
                            "Error", "Select customer"
                        )
                        return

                    customer_id = customer_map[customer_name]

                    previous_due = get_previous_due(customer_id)

                    new_due = previous_due - current_total

                    # Insert Customer Return
                    cursor.execute("""
                        INSERT INTO transaction_master
                            (customer_id, in_out)
                        VALUES (?, ?)
                    """, (customer_id, 3))

                    transaction_id = cursor.lastrowid

                    for item in items:
                        cursor.execute("""
                            INSERT INTO transaction_detail
                            (
                                transaction_master_id,
                                product_id,
                                quantity,
                                unit_price,
                                amount,
                                in_stock,
                                is_empty,
                                in_out
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            transaction_id,
                            item["product_id"],
                            item["qty"],
                            item["price"],
                            item["amount"],
                            item["qty"],
                            0,
                            3
                        ))

                    success_message = (
                        f"Customer Return Saved!\n"
                        f"Previous Balance: {previous_due:.2f}\n"
                        f"Return Value: {current_total:.2f}\n"
                        f"New Balance: {new_due:.2f}"
                    )

                conn.commit()

            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", str(e))
                return

        messagebox.showinfo("Success", success_message)

        clear_form()

    # ---------- BOTTOM BUTTONS ----------

    bottom = ttk.Frame(main)
    bottom.pack(fill="x", pady=10)

    ttk.Button(
        bottom,
        text="Save Transaction",
        command=save_invoice
    ).pack(side="right", padx=5)

    ttk.Button(
        bottom,
        text="Clear",
        command=clear_form
    ).pack(side="right", padx=5)

    # Initial screen: Supplier Purchase
    on_type_change()

# print invoice
from datetime import datetime
import webbrowser

def open_customer_payment():

    clear_content()

    main = ttk.Frame(content_frame, padding=20)
    main.pack(fill="both", expand=True)

    # ---------- VARIABLES ----------

    due_var = tk.StringVar(value="0.00")
    payment_var = tk.StringVar()
    remaining_var = tk.StringVar(value="0.00")

    # ---------- TITLE ----------

    ttk.Label(
        main,
        text="Customer Payment",
        font=("Segoe UI", 18, "bold")
    ).pack(anchor="w", pady=(0, 15))

    # ---------- CUSTOMER SECTION ----------

    customer_frame = ttk.LabelFrame(
        main,
        text="Customer Information",
        padding=15
    )
    customer_frame.pack(fill="x", pady=10)

    ttk.Label(
        customer_frame,
        text="Select Customer"
    ).grid(row=0, column=0, sticky="w", pady=8)

    customer_combo = ttk.Combobox(
        customer_frame,
        width=45,
        state="readonly"
    )
    customer_combo.grid(
        row=0, column=1, padx=10, pady=8
    )

    # Load customers
    with connect() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, address
            FROM customers
            ORDER BY id
        """)

        customers = cursor.fetchall()

    customer_map = {}

    for c in customers:
        display_name = (
            f'{c["id"]} - {c["name"]} '
            f'({c["address"] or ""})'
        )

        customer_map[display_name] = c["id"]

    customer_combo["values"] = list(customer_map.keys())

    # ---------- BALANCE SECTION ----------

    balance_frame = ttk.LabelFrame(
        main,
        text="Account Balance",
        padding=15
    )
    balance_frame.pack(fill="x", pady=10)

    ttk.Label(
        balance_frame,
        text="Previous Balance:",
        font=("Segoe UI", 11)
    ).grid(row=0, column=0, sticky="w", pady=5)

    ttk.Label(
        balance_frame,
        textvariable=due_var,
        font=("Segoe UI", 14, "bold"),
        foreground="red"
    ).grid(row=0, column=1, padx=15, sticky="w")

    # ---------- PAYMENT SECTION ----------

    payment_frame = ttk.LabelFrame(
        main,
        text="Payment Details",
        padding=15
    )
    payment_frame.pack(fill="x", pady=10)

    ttk.Label(
        payment_frame,
        text="Payment Amount:"
    ).grid(row=0, column=0, sticky="w", pady=8)

    payment_entry = ttk.Entry(
        payment_frame,
        textvariable=payment_var,
        width=25,
        font=("Segoe UI", 12)
    )
    payment_entry.grid(
        row=0, column=1, padx=10, pady=8
    )

    ttk.Label(
        payment_frame,
        text="Remaining Balance:"
    ).grid(row=1, column=0, sticky="w", pady=8)

    remaining_label = ttk.Label(
        payment_frame,
        textvariable=remaining_var,
        font=("Segoe UI", 14, "bold")
    )
    remaining_label.grid(
        row=1, column=1, padx=10, pady=8, sticky="w"
    )

    ttk.Label(
        payment_frame,
        text="Note (Optional):"
    ).grid(row=2, column=0, sticky="w", pady=8)

    note_entry = ttk.Entry(
        payment_frame,
        width=45
    )
    note_entry.grid(
        row=2, column=1, padx=10, pady=8
    )

    # ---------- BALANCE CALCULATION ----------

    def update_balance(event=None):

        try:
            previous_due = float(due_var.get())

            payment = (
                float(payment_var.get())
                if payment_var.get().strip()
                else 0
            )

            remaining = previous_due - payment

            remaining_var.set(f"{remaining:.2f}")

            if remaining <= 0:
                remaining_label.config(foreground="green")
            else:
                remaining_label.config(foreground="red")

        except ValueError:
            remaining_var.set("Invalid amount")

    def on_customer_select(event=None):

        selected = customer_combo.get()

        if selected not in customer_map:
            return

        customer_id = customer_map[selected]

        previous_due = get_previous_due(customer_id)

        due_var.set(f"{previous_due:.2f}")

        update_balance()

    customer_combo.bind(
        "<<ComboboxSelected>>",
        on_customer_select
    )

    payment_entry.bind(
        "<KeyRelease>",
        update_balance
    )
    
    last_payment_id = [None]

    # ---------- SAVE PAYMENT ----------

    def save_payment():

        selected = customer_combo.get()

        if selected not in customer_map:
            messagebox.showerror(
                "Error",
                "Please select a customer"
            )
            return

        try:
            payment_amount = float(payment_var.get())

            if payment_amount <= 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Error",
                "Enter a valid payment amount"
            )
            return

        customer_id = customer_map[selected]

        previous_due = get_previous_due(customer_id)

        remaining_due = previous_due - payment_amount

        note = note_entry.get().strip()

        try:
            with connect() as conn:
                cursor = conn.cursor()

                cursor.execute("""
                    INSERT INTO payments
                    (
                        transaction_master_id,
                        customer_id,
                        deposit_amount,
                        due_amount,
                        note
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    None,
                    customer_id,
                    payment_amount,
                    remaining_due,
                    note
                ))

                payment_id = cursor.lastrowid

                conn.commit()

                # Store the ID of the successfully saved payment
                last_payment_id[0] = payment_id

                print_btn.config(state="normal")

        except Exception as e:
            messagebox.showerror(
                "Error",
                str(e)
            )
            return

        messagebox.showinfo(
            "Success",
            f"Payment Saved Successfully!\n\n"
            f"Previous Balance: Tk. {previous_due:.2f}\n"
            f"Payment Received: Tk. {payment_amount:.2f}\n"
            f"Remaining Balance: Tk. {remaining_due:.2f}"
        )

        # Refresh balance
        due_var.set(f"{get_previous_due(customer_id):.2f}")

        payment_var.set("")
        note_entry.delete(0, tk.END)

        update_balance()
    
    def print_payment_receipt():

        if not last_payment_id[0]:
            messagebox.showwarning(
                "Warning",
                "Please save the payment first!"
            )
            return

        payment_id = last_payment_id[0]

        conn = connect()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                p.id,
                p.deposit_amount,
                p.due_amount,
                p.note,
                p.date,
                c.name,
                c.phone,
                c.address
            FROM payments p
            JOIN customers c ON p.customer_id = c.id
            WHERE p.id = ?
        """, (payment_id,))

        payment = cursor.fetchone()
        conn.close()

        if not payment:
            messagebox.showerror(
                "Error",
                "Payment record not found!"
            )
            return

        # Retrieve saved payment details
        payment_id = payment["id"]
        payment_amount = payment["deposit_amount"]
        remaining_due = payment["due_amount"]
        note = payment["note"] or ""

        customer_name = payment["name"]
        customer_phone = payment["phone"] or ""
        customer_address = payment["address"] or ""

        previous_due = remaining_due + payment_amount

        receipt_no = f"RCP-{payment_id:06d}"

        # Format saved payment date
        payment_date = payment["date"]

        # Logo path
        # logo_path = os.path.join(
        #     os.path.dirname(__file__),
        #     "logo.png"
        # ).replace(os.sep, "/")

        logo_path = resource_path("logo.png").replace(os.sep, "/")
        

        # Current system date and time
        date_now = datetime.now()
        date_bn = bangla_date(date_now)

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Payment Receipt</title>

            <style>
                body {{
                    font-family: Arial, sans-serif;
                    width: 280px;
                    margin: auto;
                    padding: 10px;
                    color: #000;
                }}

                .center {{
                    text-align: center;
                }}

                .logo {{
                    width: 65px;
                    height: auto;
                }}

                h2 {{
                    margin: 5px 0;
                    font-size: 19px;
                }}

                p {{
                    margin: 4px 0;
                    font-size: 12px;
                }}

                hr {{
                    border: none;
                    border-top: 1px dashed #000;
                    margin: 10px 0;
                }}

                table {{
                    width: 100%;
                    font-size: 13px;
                }}

                td {{
                    padding: 5px 0;
                }}

                .amount {{
                    text-align: right;
                }}

                .total {{
                    font-weight: bold;
                    font-size: 15px;
                }}

                @media print {{
                    .print-btn {{
                        display: none;
                    }}
                }}

            </style>
        </head>

        <body>

            <div class="center">

                <img src="file:///{logo_path}" class="logo">

                <h2>কৃষি বিতান</h2>

                <p>দাড়াইল দিঘী মোড়, দিনাজপুর সদর, দিনাজপুর।</p>
                <p>প্রোঃ মোঃ মোর্শেদ হারিসুল আলম</p>
                <p>মোবাইল: ০১৭১৭২৯০০১৯</p>

                <hr>

                <h3>PAYMENT RECEIPT</h3>

            </div>

            <p><b>Receipt No:</b> {receipt_no}</p>
            <p><b>Date:</b> {date_bn}</p>

            <hr>

            <p><b>Customer:</b> {customer_name}</p>
            <p><b>Phone:</b> {customer_phone}</p>
            <p><b>Address:</b> {customer_address}</p>

            <hr>

            <table>
                <tr>
                    <td>Previous Due</td>
                    <td class="amount">৳ {previous_due:.2f}</td>
                </tr>

                <tr class="total">
                    <td>Payment Received</td>
                    <td class="amount">৳ {payment_amount:.2f}</td>
                </tr>

                <tr>
                    <td>Remaining Due</td>
                    <td class="amount">৳ {remaining_due:.2f}</td>
                </tr>
            </table>

            <hr>

            <p><b>Note:</b> {note}</p>

            <div class="center">
                <p>Thank you for your payment!</p>
                <p>Visit Again.</p>

                <button class="print-btn" onclick="window.print()">
                    Print Receipt
                </button>
            </div>

        </body>
        </html>
        """

        receipt_path = os.path.join(
            os.path.dirname(__file__),
            "payment_receipt.html"
        )

        with open(receipt_path, "w", encoding="utf-8") as file:
            file.write(html)

        webbrowser.open("file:///" + receipt_path.replace("\\", "/"))

    # ---------- BUTTON ----------

    button_frame = ttk.Frame(main)
    button_frame.pack(fill="x", pady=15)

    ttk.Button(
        button_frame,
        text="Save Payment",
        command=save_payment
    ).pack(side="right", padx=5)

    print_btn = ttk.Button(
        button_frame,
        text="📄 Print Receipt",
        command=print_payment_receipt,
        state="disabled"
    )
    print_btn.pack(side="right", padx=5)

    ttk.Button(
        button_frame,
        text="Clear",
        command=lambda: [
            customer_combo.set(""),
            due_var.set("0.00"),
            payment_var.set(""),
            remaining_var.set("0.00"),
            note_entry.delete(0, tk.END)
        ]
    ).pack(side="right", padx=5)

    
def bangla_number(value):
    eng = "0123456789."
    ban = "০১২৩৪৫৬৭৮৯."

    value = str(value)

    for e, b in zip(eng, ban):
        value = value.replace(e, b)

    return value

def bangla_date(dt):
    months = {
        1: "জানুয়ারি",
        2: "ফেব্রুয়ারি",
        3: "মার্চ",
        4: "এপ্রিল",
        5: "মে",
        6: "জুন",
        7: "জুলাই",
        8: "আগস্ট",
        9: "সেপ্টেম্বর",
        10: "অক্টোবর",
        11: "নভেম্বর",
        12: "ডিসেম্বর"
    }

    # English → Bangla digits
    def bn_num(x):
        eng = "0123456789"
        ban = "০১২৩৪৫৬৭৮৯"
        x = str(x)
        for e, b in zip(eng, ban):
            x = x.replace(e, b)
        return x

    day = bn_num(dt.day)
    month = months[dt.month]
    year = bn_num(dt.year)

    hour = dt.hour
    minute = bn_num(f"{dt.minute:02d}")

    # 12-hour format + Bangla AM/PM
    if hour >= 12:
        period = "অপরাহ্ণ"
        hour = hour - 12 if hour > 12 else 12
    else:
        period = "পূর্বাহ্ণ"
        hour = 12 if hour == 0 else hour

    hour = bn_num(f"{hour:02d}")

    return f"{day} {month} {year}, {hour}:{minute} {period}"

date_bn = bangla_date(datetime.now())

# show_dashboard
def show_dashboard():
    clear_content()

    frame = ttk.Frame(content_frame, padding=20)
    frame.pack(fill="both", expand=True)

    ttk.Label(frame, text="Dashboard",
              font=("Segoe UI", 18, "bold")).pack(pady=10)

    card_frame = ttk.Frame(frame)
    card_frame.pack(pady=20)

    def create_card(title, value):
        card = ttk.Frame(card_frame, padding=20, relief="ridge")
        card.pack(side="left", padx=10)

        ttk.Label(card, text=title).pack()
        ttk.Label(card, text=value,
                  font=("Segoe UI", 18, "bold")).pack()

    create_card("Today's Sales", "৳ 0")
    create_card("Profit", "৳ 0")
    create_card("Due", "৳ 0")
    create_card("Stock", "0")

# def create_card(parent, title, variable):
#     card = ttk.Frame(parent, padding=15, relief="ridge")
#     card.pack(side="left", padx=12)

#     ttk.Label(card, text=title,
#               style="CardTitle.TLabel").pack()

#     value_label = ttk.Label(
#         card,
#         textvariable=variable,
#         style="CardValue.TLabel"
#     )
#     value_label.pack()

#     return value_label

def clear_content():
    for widget in content_frame.winfo_children():
        widget.destroy()

def open_ledger_screen():
    window = tk.Toplevel(root)
    window.title("Customer Ledger")
    window.geometry("1300x800")

    ttk.Label(window, text="Select Customer").pack(pady=5)

    customer_combo = ttk.Combobox(window, width=50)
    customer_combo.pack(pady=5)

    with connect() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, address
            FROM customers
            ORDER BY id
        """)

        customers = cursor.fetchall()


    # Display name → customer ID
    customer_map = {}

    for c in customers:

        cid = c["id"]
        name = c["name"]
        address = c["address"] or ""

        # What the user sees in the ComboBox
        display_name = f"{cid} - {name} ({address})"

        # Store the actual customer ID
        customer_map[display_name] = c["id"]


    customer_combo["values"] = list(customer_map.keys())




    columns = ("Date", "Type", "Details", "Debit", "Credit", "Balance (Due)")

    tree = ttk.Treeview(window, columns=columns, show="headings")

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center")


    tree.pack(fill="both", expand=True, pady=10)

    balance_var = tk.StringVar(value="0")

    ttk.Label(window, text="Final Balance:",
              font=("Segoe UI", 11, "bold")).pack()

    ttk.Label(window, textvariable=balance_var,
              font=("Segoe UI", 12, "bold"),
              foreground="red").pack()


    def load_ledger(event):
        name = customer_combo.get()

        if name not in customer_map:
            return

        customer_id = customer_map[name]

        for row in tree.get_children():
            tree.delete(row)

        balance = 0

        with connect() as conn:
            cursor = conn.cursor()

            # 🔹 SALES (Debit)
            cursor.execute("""
                SELECT tm.tdate, SUM(td.amount)
                FROM transaction_master tm
                JOIN transaction_detail td
                ON tm.id = td.transaction_master_id
                WHERE tm.customer_id = ? AND tm.in_out = 2
                GROUP BY tm.id
            """, (customer_id,))
            sales = cursor.fetchall()

            # CUSTOMER RETURNS (Credit)
            cursor.execute("""
                SELECT tm.tdate, SUM(td.amount)
                FROM transaction_master tm
                JOIN transaction_detail td
                    ON tm.id = td.transaction_master_id
                WHERE tm.customer_id = ? AND tm.in_out = 3
                GROUP BY tm.id
            """, (customer_id,))
            returns = cursor.fetchall()

            # 🔹 PAYMENTS (Credit)
            cursor.execute("""
                SELECT date, deposit_amount
                FROM payments
                WHERE customer_id = ?
            """, (customer_id,))
            payments = cursor.fetchall()

        # 🔥 Merge & sort
        ledger = []

        for s in sales:
            ledger.append({
                "date": s[0],
                "type": "Sale",
                "details": "Products",
                "debit": s[1],
                "credit": 0
            })

        for r in returns:
            ledger.append({
                "date": r[0],
                "type": "Customer Return",
                "details": "Returned Products",
                "debit": 0,
                "credit": r[1]
            })

        for p in payments:
            ledger.append({
                "date": p[0],
                "type": "Payment",
                "details": "Cash",
                "debit": 0,
                "credit": p[1]
            })

        # Sort by date
        ledger.sort(key=lambda x: x["date"])

        # 🔥 Running balance
        for row in ledger:
            balance += row["debit"] - row["credit"]

            tree.insert("", "end", values=(
                row["date"],
                row["type"],
                row["details"],
                row["debit"],
                row["credit"],
                balance
            ))

        balance_var.set(str(balance))


    customer_combo.bind("<<ComboboxSelected>>", load_ledger)

def open_stock_report():
    window = tk.Toplevel(root)
    window.title("Stock Report")
    window.geometry("700x500")

    columns = ("Product", "Stock", "Status")

    tree = ttk.Treeview(window, columns=columns, show="headings")

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center")

    tree.pack(fill="both", expand=True, pady=10)

    def load_stock():
        for row in tree.get_children():
            tree.delete(row)

        with connect() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT p.name,
                       IFNULL(SUM(td.in_stock), 0) as stock,
                       p.low_stock_limit
                FROM products p
                LEFT JOIN transaction_detail td
                ON p.id = td.product_id
                AND td.in_out IN (1, 3)
                GROUP BY p.id
            """)

            rows = cursor.fetchall()

        for r in rows:
            name = r["name"]
            stock = r["stock"]
            limit = r["low_stock_limit"]

            tag = "ok"

            if stock <= limit:
                status = "LOW ⚠️"
                tag = "low"
            else:
                status = "OK"

            tree.insert("", "end",
                        values=(name, stock, status),
                        tags=(tag,))

        tree.tag_configure("low", foreground="red")

    
    def show_batches(event):
        selected = tree.selection()
        if not selected:
            return

        product_name = tree.item(selected[0])["values"][0]

        batch_window = tk.Toplevel(window)
        batch_window.title(f"{product_name} - Batches")

        batch_tree = ttk.Treeview(batch_window,
                                columns=("Batch ID", "Stock"),
                                show="headings")

        batch_tree.heading("Batch ID", text="Unit Price")
        batch_tree.heading("Stock", text="Remaining")

        batch_tree.pack(fill="both", expand=True)

        with connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT td.unit_price, td.in_stock
                FROM transaction_detail td
                JOIN products p ON p.id = td.product_id
                WHERE p.name = ? AND td.in_out IN (1, 3) AND in_stock > 0
                ORDER BY td.id ASC
            """, (product_name,))

            for row in cursor.fetchall():
                batch_tree.insert("", "end",
                                values=(row["unit_price"], row["in_stock"]))

    tree.bind("<Double-1>", show_batches)    

    load_stock()





# -------- Main Window --------

APP_VERSION = "v1.3"

root = tk.Tk()
root.title("কৃষি বিতান -- Version v1.3")
root.geometry("1050x700")

# Application Window Icon
# logo_path = os.path.join(os.path.dirname(__file__), "logo.png")
logo_path = resource_path("logo.png").replace(os.sep, "/")

app_icon = ImageTk.PhotoImage(file=resource_path("logo.png"))
root.iconphoto(True, app_icon)


# ---------- PROFESSIONAL UI STYLES ----------

style = ttk.Style()
style.theme_use("clam")

style.configure("TButton", padding=6)
style.configure("TLabel", font=("Segoe UI", 10))


# Dashboard Header
style.configure(
    "Header.TLabel",
    font=("Segoe UI", 18, "bold"),
    foreground="#1f2937"
)

# Card title (small text)
style.configure(
    "CardTitle.TLabel",
    font=("Segoe UI", 10),
    foreground="#6b7280"
)

# Card value (big number)
style.configure(
    "CardValue.TLabel",
    font=("Segoe UI", 20, "bold"),
    foreground="#111827"
)

# Modern buttons
style.configure(
    "Action.TButton",
    font=("Segoe UI", 11),
    padding=8
)


# ---------- MAIN CONTAINER ----------
main_container = ttk.Frame(root)
main_container.pack(fill="both", expand=True)

# ---------- Sidebar Frame ----------

sidebar = ttk.Frame(main_container, width=300, relief="ridge")
sidebar.pack(side="left", fill="y")

# ---------- RIGHT SIDE ----------
right_frame = ttk.Frame(main_container)
right_frame.pack(side="right", fill="both", expand=True)

# ---------- TOPBAR ----------
topbar = ttk.Frame(right_frame, height=50)
topbar.pack(fill="x")

# ---------- CONTENT AREA ----------
content_frame = ttk.Frame(right_frame)
content_frame.pack(fill="both", expand=True)


# Header # need to consider
header_label = ttk.Label(topbar, 
                         text="কৃষি বিতান",
                         style="Header.TLabel")
header_label.pack(pady=5)


#------------------SIDEBAR DESIGN-------------------------


# Logo
logo_path = resource_path("logo.png")

logo_image = Image.open(logo_path)
logo_image.thumbnail((130, 130))

logo_photo = ImageTk.PhotoImage(logo_image)

logo_label = ttk.Label(sidebar, image=logo_photo)
logo_label.pack(pady=(20, 5))
logo_label.image = logo_photo


# Shop Name
ttk.Label(
    sidebar,
    text="কৃষি বিতান",
    font=("Segoe UI", 16, "bold")
).pack(pady=(0, 20))

ttk.Button(sidebar, text="🏠 Dashboard",
           width=20, command=show_dashboard).pack()

ttk.Button(sidebar, text="🧾 Sales Entry",
           width=20, command=open_sales_entry).pack()

ttk.Button(sidebar, text="💰 Customer Payment",
           width=20, command=open_customer_payment).pack()

ttk.Button(sidebar, text="🏬 Stock In",
           width=20, command=open_stock_in).pack()

ttk.Button(sidebar, text="👤 Customers",
           width=20, command=open_add_customer).pack()

ttk.Button(sidebar, text="📦 Products",
           width=20, command=open_add_product).pack()

ttk.Button(sidebar, text="🚚 Suppliers",
           width=20, command=open_add_supplier).pack()

ttk.Button(sidebar, text="📊 Ledger",
           width=20, command=open_ledger_screen).pack()

ttk.Button(sidebar, text="📦 Stock Report",
           width=20, command=open_stock_report).pack()



root.mainloop()
