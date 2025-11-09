# import necessary modules
from tkinter import *
from tkinter import ttk
import sqlite3
import tkinter.messagebox
import datetime
import math
import os
import random

# Establish connection to the database
conn = sqlite3.connect("Database\store.db")
c = conn.cursor()

# Get the current date and format it
date = datetime.datetime.now().date()
formatted_date = date.strftime("%d/%m/%Y")

# Initialize temporary lists to store session data
products_list = []  # Stores product serial numbers
product_price = []
product_quantity = []   # Stores product quantities
product_id = []

# Initialize a list to store dynamically created label widgets
labels_list = []


# Define the main application class
class Application :
    def __init__(self, master, *args, **kwargs):
        self.master = master
        self.master.title("REXINE STORE - Billing System")
        self.master.geometry("1366x768+50+20")
        self.master.config(bg="#F0F0F0") # Light gray background for the main window

        # Configure grid weights for responsiveness
        self.master.grid_rowconfigure(0, weight=1)
        self.master.grid_columnconfigure(0, weight=1)
        self.master.grid_columnconfigure(1, weight=1)

        # Left Frame (Product Selection/Input)
        self.left = Frame(master, bg="white", bd=2, relief=GROOVE)
        self.left.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.left.grid_rowconfigure(0, weight=0) # Heading
        self.left.grid_rowconfigure(1, weight=0) # Product ID input
        self.left.grid_rowconfigure(2, weight=0) # Search button
        self.left.grid_rowconfigure(3, weight=1) # Product List Table
        self.left.grid_rowconfigure(4, weight=0) # Product details
        self.left.grid_rowconfigure(5, weight=0) # Quantity/Discount
        self.left.grid_rowconfigure(6, weight=0) # Add to cart
        self.left.grid_rowconfigure(7, weight=0) # Given Amount
        self.left.grid_rowconfigure(8, weight=0) # Calculate Change
        self.left.grid_rowconfigure(9, weight=0) # Generate Bill
        self.left.grid_columnconfigure(0, weight=1)
        self.left.grid_columnconfigure(1, weight=1)


        self.heading = Label(self.left, text="REXINE STORE", font=("Times New Roman", 30, "bold"), bg="#3F51B5", fg="white", pady=10)
        self.heading.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        # Product ID Input
        self.enterid_label = Label(self.left, text="Enter Product's ID:", font=('arial 14 bold'), bg='white')
        self.enterid_label.grid(row=1, column=0, sticky="w", padx=10, pady=5)
        self.enteride = Entry(self.left, width=20, font=('arial 14'), bg='#E0E0E0', bd=2, relief=FLAT)
        self.enteride.grid(row=1, column=1, sticky="ew", padx=10, pady=5)
        self.enteride.focus()

        self.search_btn = Button(self.left, text='Search', font=("Arial", 10, "bold"), bg='#4CAF50', fg="white", command=self.ajax, bd=2, relief=RAISED)
        self.search_btn.grid(row=2, column=1, sticky="e", padx=10, pady=5)

        # Product List Table
        product_frame = Frame(self.left, bd=2, relief=SUNKEN, bg="white")
        product_frame.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=10, pady=10)

        scrolly = Scrollbar(product_frame, orient=VERTICAL)
        scrollx = Scrollbar(product_frame, orient=HORIZONTAL)

        self.product_list_table = ttk.Treeview(product_frame, columns=("id", "name", "price", "qty"), yscrollcommand=scrolly.set, xscrollcommand=scrollx.set)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.config(command=self.product_list_table.yview)
        scrollx.config(command=self.product_list_table.xview)

        self.product_list_table.heading("id", text="ID")
        self.product_list_table.heading("name", text="Product Name")
        self.product_list_table.heading("price", text="Price")
        self.product_list_table.heading("qty", text="Quantity")
        self.product_list_table["show"] = "headings"

        self.product_list_table.column("id", width=50, anchor=CENTER)
        self.product_list_table.column("name", width=200, anchor=W)
        self.product_list_table.column("price", width=100, anchor=E)
        self.product_list_table.column("qty", width=100, anchor=CENTER)
        self.product_list_table.pack(fill=BOTH, expand=1)
        self.product_list_table.bind("<ButtonRelease-1>", self.get_product_from_list)

        self.show_products() # Call a new method to populate the product list table

        # Labels for displaying product details after search
        self.sproduct_name = Label(self.left, text="", font=('arial 16 bold'), bg='white', fg='#333333')
        self.sproduct_name.grid(row=4, column=0, columnspan=2, sticky="w", padx=10, pady=5)
        self.pprice = Label(self.left, text="", font=('arial 16 bold'), bg='white', fg='#333333')
        self.pprice.grid(row=5, column=0, columnspan=2, sticky="w", padx=10, pady=5)

        # Right Frame (Invoice Display)
        self.right = Frame(master, bg="#E8EAF6", bd=2, relief=GROOVE)
        self.right.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.right.grid_rowconfigure(0, weight=0) # Date
        self.right.grid_rowconfigure(1, weight=0) # Column headers
        self.right.grid_rowconfigure(2, weight=1) # Invoice items (dynamic)
        self.right.grid_rowconfigure(3, weight=0) # Total
        self.right.grid_columnconfigure(0, weight=1)
        self.right.grid_columnconfigure(1, weight=1)
        self.right.grid_columnconfigure(2, weight=1)


        self.date_l = Label(self.right, text="Today's Date: " + str(formatted_date), font=("arial 14 bold"), bg='#C5CAE9', fg='#333333', pady=5)
        self.date_l.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 10))

        self.tproduct_name = Label(self.right, text="Product Name", font=('arial 14 bold'), bg='#9FA8DA', fg='white', padx=5, pady=5)
        self.tproduct_name.grid(row=1, column=0, sticky="ew")
        self.tquantity = Label(self.right, text="Quantity", font=('arial 14 bold'), bg='#9FA8DA', fg='white', padx=5, pady=5)
        self.tquantity.grid(row=1, column=1, sticky="ew")
        self.tamount = Label(self.right, text="Amount", font=('arial 14 bold'), bg='#9FA8DA', fg='white', padx=5, pady=5)
        self.tamount.grid(row=1, column=2, sticky="ew")

        # Label to display the total amount of the invoice
        self.total_l = Label(self.right, text="", font=('arial 24 bold'), bg='#7986CB', fg='white', pady=10)
        self.total_l.grid(row=20, column=0, columnspan=3, sticky="ew", pady=(10,0)) # Use a high row number for bottom placement

        # Display the change in a new label
        self.c_amount = Label(self.left, font=('arial 16 bold'), fg='red', bg='white')
        self.c_amount.grid(row=8, column=0, columnspan=2, sticky="w", padx=10, pady=5)
        self.c_amount.configure(text="")

        self.counter = 0 # Initialize counter for dynamic invoice items


    # Function to search for a product in the database
    def ajax(self,*args,**kwargs):
        self.get_id = self.enteride.get() # Get the product ID from the entry field

        # SQL query to fetch product details based on the ID
        query = "SELECT * FROM inventory WHERE id=?"
        result = c.execute(query, (self.get_id, )) 

        product_found = False  # Flag to check if the product exists
        for self.r in result:
            product_found = True  # Set flag to true if product is found
            self.get_id = self.r[0]
            self.get_product_name = self.r[2]
            self.get_price = self.r[5]
            self.get_stock = self.r[3]

        # Check if the product was found
        if product_found:
            # Display product details in the labels
            self.sproduct_name.configure(text="Product Name: " + str(self.get_product_name))
            self.pprice.configure(text="Price: Rs." + str(self.get_price))

            # Create the quantity and discount table
            self.quantity_l = Label(self.left, text="Enter Quantity", font=('arial 14 bold'), bg='white')
            self.quantity_l.grid(row=6, column=0, sticky="w", padx=10, pady=5)
            self.quantity_e = Entry(self.left, width=20, font=('arial 14'), bg='#E0E0E0', bd=2, relief=FLAT)
            self.quantity_e.grid(row=6, column=1, sticky="ew", padx=10, pady=5)
            self.quantity_e.focus()

            self.discount_l = Label(self.left, text="Enter Discount", font=('arial 14 bold'), bg='white')
            self.discount_l.grid(row=7, column=0, sticky="w", padx=10, pady=5)
            self.discount_e = Entry(self.left, width=20, font=('arial 14'), bg='#E0E0E0', bd=2, relief=FLAT)
            self.discount_e.grid(row=7, column=1, sticky="ew", padx=10, pady=5)
            self.discount_e.insert(END,0)

            # Button to add the product to the cart
            self.add_to_cart_btn = Button(self.left, text='Add to Shopping cart',font=("Arial",10,"bold"), bg='#FF9800', fg="white", command=self.add_to_cart, bd=2, relief=RAISED)
            self.add_to_cart_btn.grid(row=8, column=0, columnspan=2, sticky="ew", padx=10, pady=10)

            # Input fields for the amount given by the customer and button to calculate change
            self.change_l = Label(self.left, text='Given Amount', font=('arial 14 bold'),bg='white')
            self.change_l.grid(row=9, column=0, sticky="w", padx=10, pady=5)
            self.change_e = Entry(self.left, width=20, font=('arial 14'),bg='#E0E0E0', bd=2, relief=FLAT)
            self.change_e.grid(row=9, column=1, sticky="ew", padx=10, pady=5)

            self.change_btn = Button(self.left, text='Calculate Change',font=("Arial",10,"bold"), bg='#2196F3', fg="white", command=self.change_func, bd=2, relief=RAISED)
            self.change_btn.grid(row=10, column=0, columnspan=2, sticky="ew", padx=10, pady=5)

            # Button to generate the bill
            self.bill_btn = Button(self.left, text='Generate Bill', font=("Arial",12,"bold"), bg="#4CAF50", fg='white', command=self.generate_bill, bd=2, relief=RAISED)
            self.bill_btn.grid(row=11, column=0, columnspan=2, sticky="ew", padx=10, pady=10)

        else:
            # Display error message if the product is not found
            tkinter.messagebox.showinfo("Error", "Product not found.")

        
    # Function to add the product to the cart
    def add_to_cart(self,*args,**kwargs):
        # Check if the quantity field is empty
        quantity_text = self.quantity_e.get().strip()
        if not quantity_text:
            tkinter.messagebox.showinfo("Error", "Please enter the quantity.")
            return  # Exit the function if quantity is not provided
        # Get the quantitiy value from the database
        # Validate if the input is an integer
        try:
            self.quantity_value = int(self.quantity_e.get())  # Convert to integer
        except ValueError:
            tkinter.messagebox.showinfo("Error", "Please enter a valid integer quantity.")
            return  # Exit if the input is not an integer
        # Validate if the input is an integer for discount
        try:
            self.discount_value = int(self.discount_e.get())  # Convert to integer
        except ValueError:
            tkinter.messagebox.showinfo("Error", "Please enter a valid integer discount.")
            return  # Exit if the input is not an integer
                
        # Check if the requested quantity is available in stock
        if self.quantity_value > int(self.get_stock):
            tkinter.messagebox.showinfo("Error","Not that many product in our inventory..'AVAILABLE SOON'")
        else:
            # Calculate the final price after applying the discount
            self.final_price = (float(self.quantity_value) * float(self.get_price)) - (float(self.discount_e.get()))
            products_list.append(self.get_product_name) # Add product serial number to the list
            product_price.append(self.final_price)  # Add final price to the list
            product_quantity.append(self.quantity_value)  # Add quantity to the list
            product_id.append(self.get_id)  # Add product ID to the list

            # Display the added products in the invoice section
            self.current_invoice_row = 2 # Start placing items from row 2 in the right frame
            for self.p in products_list:
                self.tempproduct_name = Label(self.right, text=str(products_list[self.counter]),font=('arial 14'),bg='#E8EAF6',fg='black')
                self.tempproduct_name.grid(row=self.current_invoice_row, column=0, sticky="w", padx=5, pady=2)
                labels_list.append(self.tempproduct_name)

                self.tempqt = Label(self.right, text=str(product_quantity[self.counter]),font=('arial 14'),bg='#E8EAF6',fg='black')
                self.tempqt.grid(row=self.current_invoice_row, column=1, sticky="ew", padx=5, pady=2)
                labels_list.append(self.tempqt)

                self.tempprice = Label(self.right, text=str(product_price[self.counter]),font=('arial 14'),bg='#E8EAF6',fg='black')
                self.tempprice.grid(row=self.current_invoice_row, column=2, sticky="e", padx=5, pady=2)
                labels_list.append(self.tempprice)

                self.current_invoice_row += 1
                self.counter += 1

                # Update the total amount
                self.total_l.configure(text="Total: Rs. " + str(sum(product_price)))

                # Remove the quantity and discount input fields and reset labels
                self.quantity_l.place_forget()
                self.quantity_e.place_forget()
                self.discount_l.place_forget()
                self.discount_e.place_forget()
                self.sproduct_name.configure(text='')
                self.pprice.configure(text='')
                self.add_to_cart_btn.destroy()

    # Function to calculate the change to be returned to the customer
    def change_func(self,*args,**kwargs):
        # Check if the amount field is empty
        amount_text = self.change_e.get().strip()
        if not amount_text:
            tkinter.messagebox.showinfo("Error", "Please enter the amount.")
            return  # Exit the function if amount is not provided

        # Validate if the input is an integer
        try:
            self.amount_given = int(self.change_e.get())  # Convert to integer
        except ValueError:
            tkinter.messagebox.showinfo("Error", "Please enter a valid integer amount.")
            return  # Exit if the input is not an integer
        self.our_total = float(sum(product_price))  # Calculate the total amount
        self.to_give = self.amount_given - self.our_total # Calculate the change


        # Display the change in the pre-initialized label
        self.c_amount.configure(text="Change: Rs. " +str(self.to_give))

    # Function to generate the bill and save it in the database
    def generate_bill(self, *args, **kwargs):
        # Check if any products have been added to the cart
        if not products_list:
            tkinter.messagebox.showinfo("Error", "No products in the cart. Please add products before generating the bill.")
            return  # Exit the function if the cart is empty

        # Create a new window for displaying the bill
        directory = os.path.join(os.getcwd(), "Invoice", str(date))
        if not os.path.exists(directory):
            os.makedirs(directory)
        
        # Templates for the bill (ESCAPE SEQUENCE CHARACTERS '\')
        company = "\t\t\tRuby Fashion Corporation Pvt. Ltd.\n"
        address = "\t\t\tWadala Antop Hill, Mumbai, 400037, Maharahtra.\n"
        phone = "\t\t\tContact : 8452086250"
        dt = "\t\t\t\tDate :" + str(formatted_date) +"\n\n\n"
        sample = "\t\t\t\t\t\t____INVOICE____"
        

        table_header = "\n\n\t\t----------------------------------------------------------\n\t\tSerial No.\tProduct Name\tQuantity\t\tAmount\n\n\t\t----------------------------------------------------------"
        final = company + address + phone + dt + sample + "\n" + table_header

        # Open a file to write mode
        file_name = os.path.join(directory, str(random.randrange(5000, 10000)) + ".rtf")
        f = open(file_name, 'w')
        f.write(final)
        # Fill dynamics
        r = 1
        i = 0
        for t in products_list:
            f.write("\n\t\t" + str(r) + "\t\t" + str(products_list[i]) + "\t\t\t" + str(product_quantity[i]) + "\t\t\t" + str(product_price[i]))
            i += 1
            r += 1
        f.write("\n\n\n\t\t\t\t\t\t\tTotal: Rs. " + str(sum(product_price)))
        f.write("\n\t\t\t\t\t\t\tThanks For Buying Product.")
        f.write("\n\t\t----------------------------------------------------------")
        os.startfile(file_name,"print")
        f.close()
        
        # Decrease the stock
        self.x = 0

        initial = "SELECT * FROM inventory WHERE id =?"
        result = c.execute(initial, (product_id[self.x], ))

        for i in products_list: 
            for r in result:
                self.old_stock = r[3]
            self.new_stock = int(self.old_stock) - int(product_quantity[self.x])

            # Update the stock
            sql = "UPDATE inventory SET stock=? WHERE id = ?"
            c.execute(sql,(self.new_stock, product_id[self.x]))
            conn.commit()

            # Insert into the transaction
            sql2 = "INSERT INTO transactions (product_name, quantity, amount, date) VALUES (?,?,?,?)"
            c.execute(sql2, (products_list[self.x], product_quantity[self.x], product_price[self.x], date))
            conn.commit()

            self.x += 1

        # Clear labels and lists after generating the bill
        for a in labels_list:
            a.destroy()
            
        del(products_list[:])
        del(product_id[:])
        del(product_quantity[:])
        del(product_price[:])

        self.total_l.configure(text="") 
        self.c_amount.configure(text="")
        self.change_e.delete(0,END)
        self.enteride.delete(0,END)
    
        tkinter.messagebox.showinfo("Success","Bill generated and printed successfully.")

    def show_products(self):
        # Function to retrieve and display all product records from the database
        con = sqlite3.connect("Database\store.db")
        cur = con.cursor()
        try:
            cur.execute("select id, product_name, sellPrize, stock from inventory")
            rows = cur.fetchall()
            self.product_list_table.delete(*self.product_list_table.get_children())
            for row in rows:
                self.product_list_table.insert('', END, values=row)
        except Exception as ex:
            tkinter.messagebox.showerror("Error", f"Error due to : {str(ex)}", parent=self.master)

    def get_product_from_list(self, ev):
        f = self.product_list_table.focus()
        content = (self.product_list_table.item(f))
        row = content['values']
        self.enteride.delete(0, END)
        self.enteride.insert(END, row[0])
        self.ajax() # Call ajax to display product details

# Initialize the main application window and run the application
root = Tk()
b = Application(root)
# The geometry and title are now set within the Application's __init__ method
# root.geometry("1366x768+50+20")
# root.title("Bill Generate!")

root.mainloop() 