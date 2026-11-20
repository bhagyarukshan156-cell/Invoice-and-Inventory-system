import sqlite3
from fontTools.misc.cython import returns
from Classes import product,customer,customer_list,product_list
import customtkinter as ctk
from CTkTable import CTkTable
from datetime import date,timedelta,datetime
import calendar
from fpdf import FPDF
import ctypes
import json
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import os

con=sqlite3.connect('inventory_and_invoice.db')
c=con.cursor()

c.execute("""CREATE TABLE IF NOT EXISTS owner_details(name text,address text,email text)""")

c.execute("""CREATE TABLE IF NOT EXISTS product(name text,price integer,quantity integer)""")



c.execute("""CREATE TABLE IF NOT EXISTS customer(name text,phone text,address text)""")


c.execute("""CREATE TABLE IF NOT EXISTS daily_sales_summery(date,sold_items text,quantity text,total_value text,customer text)""")
c.execute("""CREATE TABLE IF NOT EXISTS terms_and_taxes(terms text,taxes text)""")
c.execute("""CREATE TABLE IF NOT EXISTS graph_for_daily_summery(date,total integer)""")


app=ctk.CTk()
app.title("Invoice and Inventory")
app.geometry("1150x400")
app.resizable(False,True)
ctk.set_appearance_mode("light")

separator=ctk.CTkFrame(app,width=2,height=250,fg_color="gray")
separator.pack(side="left",fill="y",padx=170)

invoice_list=[]
x=date.today()
today=x.strftime("%Y-%m-%d")
yesterday=(date.today()-timedelta(days=1)).strftime("%Y-%m-%d")
first_date_of_this_month=date(x.year,x.month,1)
last_date_of_prev_month=date.fromordinal(first_date_of_this_month.toordinal()-1)


total_of_total=0
yesterday_total=0
monthly_total=0
invoice_number=0
paid_amounts=0
ter=0
ta=0


#creating a table for daily sales summery
daily_summery = ctk.CTkLabel(app, text="Daily Sales Summery:")
daily_summery.place(x=190, y=20)
c.execute("SELECT * FROM daily_sales_summery WHERE date=?", (today,))
summery_data = c.fetchall()

summery_table_data = [["Date","Sold Items", "Quantity","Total Value $","Customer"]] + summery_data
Daily_summery_table = CTkTable(master=app, values=summery_table_data, colors=["#FFFFFF", "#FFFFFF"],
                          header_color="#2A8CFF", corner_radius=10)
Daily_summery_table.place(x=210, y=50)

total_frame=ctk.CTkFrame(app,width=220,height=60)
yesterday_total_frame=ctk.CTkFrame(app,width=220,height=60)
monthly_total_frame=ctk.CTkFrame(app,width=220,height=60)



total_label=ctk.CTkLabel(total_frame, text="TODAY TOTAL")
total_label.place(x=55, y=0)
yesterday_total_label=ctk.CTkLabel(yesterday_total_frame, text="YESTERDAY TOTAL")
yesterday_total_label.place(x=55, y=0)
monthly_total_label=ctk.CTkLabel(monthly_total_frame, text="MONTHLY TOTAL")
monthly_total_label.place(x=55, y=0)


total_label_value = ctk.CTkLabel(total_frame,text="..$..")
total_label_value.place(x=55, y=20)
total_label_value_increase_or_decrease = ctk.CTkLabel(total_frame)
total_label_value_increase_or_decrease.place(x=150, y=20)
yesterday_total_label_value = ctk.CTkLabel(yesterday_total_frame,text="..$..")
yesterday_total_label_value.place(x=55, y=20)
monthly_total_label_value = ctk.CTkLabel(monthly_total_frame,text="..$..")
monthly_total_label_value.place(x=55, y=20)
monthly_total_label_value_increase_or_decrease=ctk.CTkLabel(monthly_total_frame)
monthly_total_label_value_increase_or_decrease.place(x=150, y=20)

#the yesterday total
c.execute("SELECT * FROM daily_sales_summery WHERE date=?", (yesterday,))
data = c.fetchall()
if data is not None:
    for j in data:
        yesterday_total += int(j[3])

yesterday_total_label_value.configure(text=f"${yesterday_total}")

#the today total
c.execute("SELECT * FROM daily_sales_summery WHERE date=?", (today,))
data = c.fetchall()
if data is not None:
    for i in data:
        total_of_total += int(i[3])
diference=total_of_total-yesterday_total
if diference>=0:
    total_label_value_increase_or_decrease.configure(text=f"+ {diference/100}%",text_color="green")
else:
    total_label_value_increase_or_decrease.configure(text=f" {diference / 100}%",text_color="red")
total_label_value.configure(text=f"${total_of_total}")


#the monthly total
c.execute("SELECT SUM(total_value) FROM daily_sales_summery WHERE date>=?",(str(first_date_of_this_month),))
resul=c.fetchone()[0]
c.execute("SELECT SUM(total_value) FROM daily_sales_summery WHERE date<=?",(str(last_date_of_prev_month),))
resul_for_prev_month=c.fetchone()[0]

monthly_total=resul if resul else 0
prev_month_total=resul_for_prev_month if resul_for_prev_month is not None else 0
di_of_totals=monthly_total-prev_month_total
if di_of_totals>=0:
    monthly_total_label_value_increase_or_decrease.configure(text=f"+ {di_of_totals/100}%",text_color="green")
else:
    monthly_total_label_value_increase_or_decrease.configure(text=f" {di_of_totals / 100}%",text_color="red")
monthly_total_label_value.configure(text=f"${monthly_total}")

if os.path.exists("frame_position.txt"):
    with open("frame_position.txt","r")as f:
        y=int(f.read())
else:
    y=260

def moving():
    global y
    y+=10

    total_frame.place(x=200,y=y)
    yesterday_total_frame.place(x=450,y=y)
    monthly_total_frame.place(x=700,y=y)

    with open("frame_position.txt","w")as f:
        f.write(str(y))

total_frame.place(x=200,y=y)
yesterday_total_frame.place(x=450,y=y)
monthly_total_frame.place(x=700,y=y)

def refresh_summary_table():
    global today,Daily_summery_table
    Daily_summery_table.destroy()
    c.execute("SELECT * FROM daily_sales_summery WHERE date=?", (today,))
    data = c.fetchall()
    table_data = [["Date", "Sold Items", "Quantity", "Total Value $", "Customer"]] + data
    Daily_summery_table = CTkTable(master=app, values=table_data, header_color="#2A8CFF", corner_radius=10)
    Daily_summery_table.place(x=210, y=30)



customer_window=None
customer_table=None
def customers():
    # creating the table for customer database,and customer window
    global choice
    global customer_window
    global customer_table
    customer_window = ctk.CTkToplevel(app)
    customer_window.title("Customers")
    customer_window.geometry("800x400")
    customer_window.resizable(False,True)
    customer_label=ctk.CTkLabel(customer_window,text="Customer Database")
    customer_label.place(x=10,y=0)
    c.execute("SELECT * FROM customer")
    Customer_data=c.fetchall()

    customer_table_data=[["Name","Phone","Address"]]+Customer_data
    customer_table=CTkTable(master=customer_window,values=customer_table_data,colors=["#FFFFFF","#FFFFFF"],header_color="#2A8CFF",corner_radius=10)
    customer_table.place(x=10,y=30)
    def refresh_table():
        global customer_table
        c.execute("SELECT * FROM customer")
        data=c.fetchall()
        table_data=[["Name","phone","Address"]]+data
        customer_table.destroy()
        customer_table = CTkTable(master=customer_window, values=table_data,header_color="#2A8CFF", corner_radius=10)
        customer_table.place(x=10, y=30)




    #creating feature for search customer
    def search():
        label_for_name=ctk.CTkLabel(customer_window,text="Name:")
        label_for_name.place(x=550,y=130)
        label_name=ctk.CTkLabel(customer_window,text="")
        label_name.place(x=595,y=130)
        label_for_phone = ctk.CTkLabel(customer_window, text="Phone:")
        label_for_phone.place(x=550, y=150)
        label_phone = ctk.CTkLabel(customer_window, text="")
        label_phone.place(x=595, y=150)
        label_for_address = ctk.CTkLabel(customer_window, text="Address:")
        label_for_address .place(x=550, y=170)
        label_address  = ctk.CTkLabel(customer_window, text="")
        label_address .place(x=610, y=170)
        input=ctk.CTkInputDialog(text="Enter the name of the customer")
        name=input.get_input()
        if name:
            c.execute("SELECT * FROM customer WHERE name=?", (name,))
            result = c.fetchone()
            if result is not None:
                label_name.configure(text=result[0])
                label_phone.configure(text=result[1])
                label_address.configure(text=result[2])
                return
            label_name.configure(text="There is no customer with that name!")
            label_phone.configure(text="There is no customer with that name!")
            label_address.configure(text="There is no address for the customer!")
        else:
            return None

    def add():
        add=ctk.CTkToplevel(app)
        add.title("Add customer")
        add.geometry("350x250")
        add.resizable(False, False)

        name = ctk.CTkEntry(add, placeholder_text="Customer Name")
        name.place(x=110, y=0)
        phone = ctk.CTkEntry(add, placeholder_text="Phone")
        phone.place(x=110, y=40)
        address = ctk.CTkEntry(add, placeholder_text="Address")
        address.place(x=110, y=80)
        name_label = ctk.CTkLabel(add, text="Customer Name:")
        name_label.place(x=10, y=0)
        phone_label = ctk.CTkLabel(add, text="Phone:")
        phone_label.place(x=10, y=40)
        address_label = ctk.CTkLabel(add, text="Address:")
        address_label.place(x=10, y=80)

        def save():
            nam = name.get()
            pho = phone.get()
            addr=address.get()
            if nam and pho  :
                c.execute("INSERT INTO customer(name,phone,address) VALUES(?,?,?)", (nam, pho,addr))
                con.commit()
                refresh_table()
                add.destroy()

        save_products = ctk.CTkButton(add, text="Save", command=save)
        save_products.place(x=100, y=200)

    def update():
        update = ctk.CTkToplevel(app)
        update.title("Update customer")
        update.geometry("350x250")
        update.resizable(False, False)

        name = ctk.CTkEntry(update, placeholder_text="Enter the customer Name")
        name.place(x=110, y=0)
        stat = ctk.CTkEntry(update, placeholder_text="Enter what you want to update")
        stat .place(x=110, y=40)
        value = ctk.CTkEntry(update, placeholder_text="Enter the new value")
        value.place(x=110, y=80)
        name_label = ctk.CTkLabel(update, text="Customer Name:")
        name_label.place(x=10, y=0)
        stat_label = ctk.CTkLabel(update, text="Stat:")
        stat_label.place(x=10, y=40)
        value_label = ctk.CTkLabel(update, text="New value:")
        value_label.place(x=10, y=80)
        
        def save():
            up = name.get()
            choice = stat.get()
            new=value.get()
            if choice == "name":
                new = value.get()
                c.execute("UPDATE customer SET name=? WHERE name=?", (new, up))

            elif choice == "phone":
                new = value.get()
                c.execute("UPDATE customer SET phone=? WHERE name=?", (new, up))

            elif choice == "address":
                new = value.get()
                c.execute("UPDATE customer SET address=? WHERE name=?", (new, up))
            con.commit()
            refresh_table()
            update.destroy()

        save_products = ctk.CTkButton(update, text="Save", command=save)
        save_products.place(x=100, y=200)


    def delete():
        input = ctk.CTkInputDialog(text="Enter the name of the customer")
        delete = input.get_input()
        c.execute("SELECT * FROM customer WHERE name=?", (delete,))
        result = c.fetchone()
        if result is not None:
            c.execute("DELETE FROM customer WHERE name=?", (result[0],))
            con.commit()
            refresh_table()

    search_button = ctk.CTkButton(customer_window, text="Search Customers", command=search)
    search_button.place(x=550, y=100)
    add_button = ctk.CTkButton(customer_window, text="Add Customers", command=add)
    add_button.place(x=550, y=10)
    update_button = ctk.CTkButton(customer_window, text="Update Customers", command=update)
    update_button.place(x=550, y=40)
    delete_button = ctk.CTkButton(customer_window, text="Delete Customers", command=delete)
    delete_button.place(x=550, y=70)

customer_button=ctk.CTkButton(app,text="Customers",command=customers)
customer_button.place(x=10,y=10)


#create a table for products and product window
product_table=None
product_window=None
def products():
    global product_table
    global product_window
    product_window=ctk.CTkToplevel(app)
    product_window.title("Products")
    product_window.geometry("800x400")
    product_window.resizable(False,True)
    prodict_label=ctk.CTkLabel(product_window,text="Products")
    prodict_label.place(x=10,y=0)
    c.execute("SELECT * FROM product")
    product_data=c.fetchall()
    product_window.protocol("WM_DELETE_WINDOW",on_close)


    product_table_data=[["Name","price $","quantity"]]+product_data

    product_table=CTkTable(master=product_window,values=product_table_data,colors=["#FFFFFF","#FFFFFF"],header_color="#2A8CFF",corner_radius=10)
    product_table.place(x=10,y=30)
    def refresh_table():
        c.execute("SELECT * FROM product")
        data=c.fetchall()
        table_data=[["Name","price $","quantity"]]+data
        global product_table
        product_table.destroy()
        product_table=CTkTable(master=product_window,values=table_data,colors=["#FFFFFF","#FFFFFF"],header_color="#2A8CFF",corner_radius=10)
        product_table.place(x=10, y=30)

    def Add():
        add=ctk.CTkToplevel(app)
        add.title("Add product")
        add.geometry("350x250")
        add.resizable(False,False)

        name=ctk.CTkEntry(add,placeholder_text="Product Name")
        name.place(x=90,y=0)
        price = ctk.CTkEntry(add, placeholder_text="Product Price")
        price.place(x=90, y=40)
        quantity = ctk.CTkEntry(add, placeholder_text="Product Quantity")
        quantity.place(x=90, y=80)
        name_label=ctk.CTkLabel(add,text="Name:")
        name_label.place(x=10,y=0)
        price_label = ctk.CTkLabel(add, text="Price:")
        price_label.place(x=10, y=40)
        quantity_label = ctk.CTkLabel(add, text="Quantity:")
        quantity_label.place(x=10, y=80)

        def save():
            nam=name.get()
            pri=price.get()
            qua=quantity.get()
            if nam and pri and qua:
                c.execute("INSERT INTO product(name,price,quantity) VALUES(?,?,?)",(nam,pri,qua))
                con.commit()
                refresh_table()
                add.destroy()
            
        save_products=ctk.CTkButton(add,text="Save",command=save)
        save_products.place(x=100,y=200)

    def Delete():
        input=ctk.CTkInputDialog(text="Enter the name of the product")
        delete=input.get_input()
        c.execute("SELECT * FROM product WHERE name=?", (delete,))
        result = c.fetchone()
        if result is not None:
            c.execute("DELETE FROM product WHERE name=?",(result[0],))
            con.commit()
            refresh_table()

    def Update():
        input=ctk.CTkInputDialog(text="Enter the name of the product you want to update")
        update=input.get_input()
        c.execute("SELECT * FROM product WHERE name=?", (update,))
        result = c.fetchone()
        if result is not None:
            choice=ctk.CTkInputDialog(text="Enter what you want to update")
            stuf=choice.get_input()
            if stuf=="name":
                name = ctk.CTkInputDialog(text="Enter new value")
                up=name.get_input()
                c.execute("UPDATE product SET name=? WHERE name=?",(up,update))
                con.commit()
                refresh_table()
            elif stuf=="price":
                price = ctk.CTkInputDialog(text="Enter new value")
                up = price.get_input()
                c.execute("UPDATE product SET price=? WHERE name=?", (up, update))
                con.commit()
                refresh_table()
            elif stuf=="quantity":
                quantity = ctk.CTkInputDialog(text="Enter new value")
                up = quantity.get_input()
                c.execute("UPDATE product SET quantity=? WHERE name=?", (up,update))
                con.commit()
                refresh_table()


    add_product_button=ctk.CTkButton(product_window,text="Add product",command=Add)
    add_product_button.place(x=480,y=30)
    delete_products=ctk.CTkButton(product_window,text="Delete products",command=Delete)
    delete_products.place(x=480,y=60)
    update_products = ctk.CTkButton(product_window, text="Update products", command=Update)
    update_products.place(x=480, y=90)

def on_close():
    global product_table,product_window
    product_window.destroy()
    product_table=None
    product_window=None

owner_name=""
owner_address=""
owner_email=""
def owner():
    global owner_name,owner_email,owner_address
    owner_window = ctk.CTkToplevel(app)
    owner_window.title("Business info")
    owner_window.geometry("350x250")
    owner_window.resizable(False, False)

    name = ctk.CTkEntry(owner_window, placeholder_text="Business or Owner name")
    name.place(x=90, y=0)
    ow_address = ctk.CTkEntry(owner_window, placeholder_text="Address")
    ow_address.place(x=90, y=40)
    ow_email = ctk.CTkEntry(owner_window, placeholder_text="Email")
    ow_email.place(x=90, y=80)
    name_label = ctk.CTkLabel(owner_window, text="Name:")
    name_label.place(x=10, y=0)
    ow_address_label = ctk.CTkLabel(owner_window, text="Address:")
    ow_address_label.place(x=10, y=40)
    ow_email_label = ctk.CTkLabel(owner_window, text="Email:")
    ow_email_label.place(x=10, y=80)

    owner_name=name.get()
    owner_address=ow_address.get()
    owner_email=ow_email.get()

    def save():
        owner_name = name.get()
        owner_address = ow_address.get()
        owner_email = ow_email.get()
        if owner_name and owner_address and owner_email:
            c.execute("INSERT INTO owner_details(name,address,email) VALUES(?,?,?)", (owner_name, owner_address, owner_email))
            con.commit()
            owner_window.destroy()

    save_products = ctk.CTkButton(owner_window, text="Save", command=save)
    save_products.place(x=100, y=200)

def terms():
    global ter,ta
    term_window = ctk.CTkToplevel(app)
    term_window.title("Sell product")
    term_window.geometry("350x250")
    term_window.resizable(False, False)

    term = ctk.CTkEntry(term_window, placeholder_text="Terms")
    term.place(x=90, y=0)
    Tax = ctk.CTkEntry(term_window, placeholder_text="Tax percentages")
    Tax.place(x=90, y=40)
    term_label = ctk.CTkLabel(term_window, text="Terms:")
    term_label.place(x=10, y=0)
    Tax_label = ctk.CTkLabel(term_window, text="Taxes:")
    Tax_label.place(x=10, y=40)

    def save():
        global ter, ta
        ter=term.get()
        ta=Tax.get()
        if ter or ta:
            c.execute("INSERT INTO terms_and_taxes(terms,taxes) VALUES(?,?,?)",(ter, ta))
            con.commit()
            term_window.destroy()

    term_and_taxes = ctk.CTkButton(term_window, text="Save", command=save)
    term_and_taxes.place(x=100, y=200)

def is_int(text):
    try:
        int(text)
        return True
    except ValueError:
        return False

def is_string(text):
    try:
        int(text)
        return False
    except:
        pass

    try:
        datetime.strptime(text,"%Y-%m-%d")
        return False
    except:
        pass
    return True

def selling():
    global invoice_list,invoice_number,ter,ta,total_value
    invoice_list=[]
    c.execute("SELECT * FROM owner_details")
    result = c.fetchone()
    if result :
        sell_window = ctk.CTkToplevel(app)
        sell_window.title("Sell product")
        sell_window.geometry("350x250")
        sell_window.resizable(False, False)

        name = ctk.CTkEntry(sell_window, placeholder_text="Product Name")
        name.place(x=90, y=0)
        quantity = ctk.CTkEntry(sell_window, placeholder_text="Product quantity")
        quantity.place(x=90, y=40)
        customer_name= ctk.CTkEntry(sell_window, placeholder_text="Customer Name")
        customer_name.place(x=90,y=80)
        paid = ctk.CTkEntry(sell_window, placeholder_text="paid amount")
        paid.place(x=90, y=120)
        name_label = ctk.CTkLabel(sell_window, text="Name:")
        name_label.place(x=10, y=0)
        quantity_label = ctk.CTkLabel(sell_window, text="Quantity:")
        quantity_label.place(x=10, y=40)
        Customer_label = ctk.CTkLabel(sell_window, text="Customer:")
        Customer_label.place(x=10, y=80)
        paid_label = ctk.CTkLabel(sell_window, text="paid amount:")
        paid_label.place(x=10, y=120)



        def refresh_table():
            global product_table
            global product_window
            if product_window is None:
                return
            c.execute("SELECT * FROM product")
            data=c.fetchall()
            table_data=[["Name","price $","quantity"]]+data

            if product_table:
                product_table.destroy()
            product_table=CTkTable(master=product_window,values=table_data,colors=["#FFFFFF","#FFFFFF"],header_color="#2A8CFF",corner_radius=10)
            product_table.place(x=10, y=30)

        def sell():
            global invoice_list,paid_amounts,today,total_of_total
            nam = name.get()
            qua = quantity.get()
            cus = customer_name.get()
            pa=paid.get()
            if is_int(qua) and is_int(pa) and is_string(cus):
                invoice_dict = {"name": nam, "quantity": qua, "customer": cus}
                c.execute("SELECT * FROM product WHERE name=?", (nam,))
                result = c.fetchone()
                if result is not None:
                    if int(qua) <= int(result[2]):
                        new_quantity = int(result[2]) - int(qua)
                        value = int(qua) * int(result[1])
                        c.execute("UPDATE product SET quantity=? WHERE name=?", (new_quantity, nam))
                        c.execute(
                            "INSERT INTO daily_sales_summery(date,sold_items,quantity,total_value,customer) VALUES(?,?,?,?,?)",
                            (today, nam, qua, value, cus))

                        invoice_list.append(invoice_dict)
                        paid_amounts += int(paid.get())
                        con.commit()
                        refresh_table()
                        refresh_summary_table()
                    else:
                        msg = ctypes.windll.user32.MessageBoxW(0, "Out of stocks!", "Reminder", 1)
                        print(msg)
                else:
                    msg = ctypes.windll.user32.MessageBoxW(0, "There is no product with that name or stock over!",
                                                           "Reminder", 1)
                    print(msg)
            else:
                msg = ctypes.windll.user32.MessageBoxW(0, "input correct data types (text,integers)!", "Reminder", 1)
                print(msg)

        def done():
            global invoice_list,invoice_number,paid_amounts,total_of_total,total_value,monthly_total

            pdf = FPDF('p', 'mm', 'Letter')
            pdf.add_page()
            subtotal = 0
            y = 120
            invoice_number += 1
            ps = paid.get()
            total_of_total=0

            c.execute("SELECT COUNT(*) FROM daily_sales_summery WHERE date=?", (today,))
            count = c.fetchone()[0]


            c.execute("SELECT * FROM daily_sales_summery WHERE date=?", (today,))
            data = c.fetchall()
            if data is not None:
                for i in data:
                    total_of_total += int(i[3])
            diference = total_of_total - yesterday_total
            if diference >= 0:
                total_label_value_increase_or_decrease.configure(text=f"+ {diference / 100}%", text_color="green")
            else:
                total_label_value_increase_or_decrease.configure(text=f"- {diference / 100}%", text_color="red")
            total_label_value.configure(text=f"${total_of_total}")



            for i in invoice_list:
                nam = i["name"]
                qua = i["quantity"]
                cus = i["customer"]
                price = 0
                total = 0
# owner details
                c.execute("SELECT * FROM owner_details")
                result = c.fetchone()

                pdf.set_xy(20, 20)
                pdf.set_text_color(0, 0, 0)
                pdf.set_font('helvetica', 'B', 10)
                pdf.cell(40, 10, result[0])

                pdf.set_xy(20, 25)
                pdf.set_text_color(0, 0, 0)
                pdf.set_font('helvetica', '', 10)
                pdf.cell(40, 10, result[1])

                pdf.set_xy(20, 30)
                pdf.set_text_color(0, 0, 0)
                pdf.set_font('helvetica', '', 10)
                pdf.cell(40, 10, result[2])

# INVOICE topic
                pdf.set_xy(20, 40)
                pdf.set_text_color(86, 218, 236)
                pdf.set_font('helvetica', '', 20)
                pdf.cell(40, 10, "INVOICE")

# product info
                c.execute("SELECT * FROM product WHERE name=?", (nam,))
                result = c.fetchone()
                pdf.set_xy(15, 120)
                pdf.set_text_color(0, 0, 0)
                pdf.set_font('helvetica', '', 10)

                if result is not None:
                    pri = result[1]
                    price = f"{result[1]:.2f}"
                    to = int(pri) * int(qua)
                    total = f"{to:.2f}"
                    subtotal += to

                    pdf.set_xy(15, y)
                    pdf.cell(40, 10, nam, align='C', ln=True)


                    pdf.set_xy(55, y)
                    pdf.set_text_color(0, 0, 0)
                    pdf.set_font('helvetica', '', 10)
                    pdf.cell(40, 10, qua, align='C', ln=True)

                    pdf.set_xy(95, y)
                    pdf.set_text_color(0, 0, 0)
                    pdf.set_font('helvetica', '', 10)
                    pdf.cell(40, 10, price, align='C', ln=True)

                    pdf.set_xy(145, y)
                    pdf.set_text_color(0, 0, 0)
                    pdf.set_font('helvetica', '', 10)
                    pdf.cell(40, 10, total, align='C', ln=True)
                    y += 6
# Bill to
                pdf.set_xy(20, 55)
                pdf.set_text_color(0, 0, 0)
                pdf.set_font('helvetica', 'B', 10)
                pdf.cell(40, 10, "BILL TO")

# customer info
                pdf.set_xy(20, 60)
                pdf.set_text_color(0, 0, 0)
                pdf.set_font('helvetica', '', 10)
                pdf.cell(40, 10, cus, align='L')

                c.execute("SELECT * FROM customer WHERE name=?", (i["customer"],))
                result = c.fetchone()
                if result is not None:
                    pdf.set_xy(20, 65)
                    pdf.set_text_color(0, 0, 0)
                    pdf.set_font('helvetica', '', 10)
                    pdf.cell(40, 10, result[2], align='L')

# right side info
                date = today

                pdf.set_xy(150, 55)
                pdf.set_text_color(0, 0, 0)
                pdf.set_font('helvetica', 'B', 10)
                pdf.cell(40, 10, "INVOICE #")

                pdf.set_xy(170, 60)
                pdf.set_text_color(0, 0, 0)
                pdf.set_font('helvetica', '', 10)
                pdf.cell(40, 10, date)

                pdf.set_xy(158, 60)
                pdf.set_text_color(0, 0, 0)
                pdf.set_font('helvetica', 'B', 10)
                pdf.cell(40, 10, "DATE")

                pdf.set_xy(170, 65)
                pdf.set_text_color(0, 0, 0)
                pdf.set_font('helvetica', '', 10)
                pdf.cell(40, 10, date)

                pdf.set_xy(150, 65)
                pdf.set_text_color(0, 0, 0)
                pdf.set_font('helvetica', 'B', 10)
                pdf.cell(40, 10, "DUE DATE")

                pdf.set_xy(156, 70)
                pdf.set_text_color(0, 0, 0)
                pdf.set_font('helvetica', 'B', 10)
                pdf.cell(40, 10, "TERMS")

                pdf.set_xy(170, 70)
                pdf.set_text_color(0, 0, 0)
                pdf.set_font('helvetica', '', 10)
                pdf.cell(40, 10, str(ter))

# separation line
                pdf.set_draw_color(80, 80, 80)
                pdf.set_line_width(0.3)
                pdf.line(10, 90, 200, 90)

# table
                pdf.set_xy(15, 110)
                pdf.set_fill_color(175, 205, 225)
                pdf.set_text_color(80, 80, 80)
                pdf.set_font("helvetica", "B", size=9)
                pdf.cell(40, 8, "PRODUCT", fill=True, align='C')

                pdf.set_xy(55, 110)
                pdf.set_fill_color(175, 205, 225)
                pdf.set_text_color(80, 80, 80)
                pdf.set_font("helvetica", "B", size=9)
                pdf.cell(40, 8, "QTY", fill=True, align='C')

                pdf.set_xy(95, 110)
                pdf.set_text_color(80, 80, 80)
                pdf.set_font("helvetica", "B", size=9)
                pdf.cell(40, 8, "PRICE", fill=True, align='C')

                pdf.set_xy(135, 110)
                pdf.set_text_color(80, 80, 80)
                pdf.set_font("helvetica", "B", size=9)
                pdf.cell(60, 8, "TOTAL PRICE", fill=True, align='C')

# second separation line
                y1=len(invoice_list)*5
                x1=130+y1
                pdf.set_draw_color(80, 80, 80)
                pdf.set_line_width(0.3)
                pdf.line(10, x1, 200, x1)

                x2=135+y1
                pdf.set_xy(20, x2)
                pdf.set_fill_color(255, 255, 255)
                pdf.set_font("helvetica", "B", size=8)
                pdf.cell(60, 8, "Thank you for your business and have a greate day!", fill=True, align='C')

# other info
                pdf.set_xy(110, x2)
                pdf.set_fill_color(255, 255, 255)
                pdf.set_font("helvetica", "B", size=9)
                pdf.cell(40, 8, "SUBTOTAL", fill=True, align='L')

                x3=141+y1
                pdf.set_xy(110, x3)
                pdf.set_fill_color(255, 255, 255)
                pdf.set_font("helvetica", "B", size=9)
                pdf.cell(40, 8, f"TAX({ta}%)", fill=True, align='L')

                x4=147+y1
                pdf.set_xy(110, x4)
                pdf.set_fill_color(255, 255, 255)
                pdf.set_font("helvetica", "B", size=9)
                pdf.cell(40, 8, "TOTAL", fill=True, align='L')

                x5 = +153 + y1
                pdf.set_xy(110, x5)
                pdf.set_fill_color(255, 255, 255)
                pdf.set_font("helvetica", "B", size=9)
                pdf.cell(40, 8, "PAID AMOUNT", fill=True, align='L')

                x6=+161+y1
                pdf.set_xy(110, x6)
                pdf.set_fill_color(255, 255, 255)
                pdf.set_font("helvetica", "B", size=9)
                pdf.cell(40, 8, "BALANCE DUE", fill=True, align='L')

            b = len(invoice_list) * 5
            a1 = 134 + b
            pdf.set_xy(131, a1)
            pdf.set_text_color(0, 0, 0)
            pdf.set_font('helvetica', '', 10)
            pdf.cell(40, 10, f"{subtotal:.2f}", align='R', ln=True)

            a2 = 140 + b
            taxes = int(subtotal) * int(ta) / 100
            pdf.set_xy(131, a2)
            pdf.set_text_color(0, 0, 0)
            pdf.set_font('helvetica', '', 10)
            pdf.cell(40, 10, f"{taxes:.2f}", align='R', ln=True)

            a3 = 146 + b
            final_total = int(subtotal) + int(taxes)
            pdf.set_xy(131, a3)
            pdf.set_text_color(0, 0, 0)
            pdf.set_font('helvetica', '', 10)
            pdf.cell(40, 10, f"{final_total:.2f}", align='R', ln=True)

            a4 = 152 + b
            pdf.set_xy(131, a4)
            pdf.set_text_color(0, 0, 0)
            pdf.set_font("helvetica", "", 10)
            pdf.cell(40, 10, f"{int(paid_amounts):.2f}", align='R', ln=True)

            a5 = 160 + b
            due_amount=int(final_total)-int(paid_amounts)
            pdf.set_xy(131, a5)
            pdf.set_text_color(0, 0, 0)
            pdf.set_font('helvetica', 'B', 13)
            pdf.cell(40, 10, f"{due_amount:.2f}", align='R', ln=True)



            pdf.set_xy(170, 55)
            pdf.set_text_color(0, 0, 0)
            pdf.set_font('helvetica', '', 10)
            pdf.cell(40, 10, str(invoice_number))



            pdf.output("testing.pdf")
            sell_window.destroy()

        sell_button = ctk.CTkButton(sell_window, text="Sold", command=sell)
        sell_button.place(x=180, y=200)
        done_button = ctk.CTkButton(sell_window, text="Done", command=done)
        done_button.place(x=20, y=200)

    else:
        result = ctypes.windll.user32.MessageBoxW(0, "You must input your Business or Owner information's inside 'Your information's'", "Reminder", 1)
        print(result)


def is_valid_date(date_text):
    try:
        datetime.strptime(date_text,"%Y-%m-%d")
        return True
    except ValueError:
        return False
def search_sales():
    input = ctk.CTkInputDialog(text="The date you want to search")
    search_date = input.get_input()
    if is_valid_date(search_date):
        c.execute("SELECT * FROM daily_sales_summery WHERE date=?", (search_date,))
        result = c.fetchone()
        yesterday_total=0
        total_of_total=0

        search_obj=datetime.strptime(search_date,"%Y-%m-%d")
        yesterday_obj=search_obj-timedelta(days=1)
        yesterday=yesterday_obj.strftime("%Y-%m-%d")


        if result is not None:
            summery_window = ctk.CTkToplevel(app)
            summery_window.title("summery_window")
            summery_window.geometry("800x600")
            summery_window.resizable(False, False)

            total_frame = ctk.CTkFrame(summery_window, width=220, height=60)
            yesterday_total_frame = ctk.CTkFrame(summery_window, width=220, height=60)
            monthly_total_frame = ctk.CTkFrame(summery_window, width=220, height=60)

            total_label = ctk.CTkLabel(total_frame, text="TODAY TOTAL")
            total_label.place(x=55, y=0)
            yesterday_total_label = ctk.CTkLabel(yesterday_total_frame, text="YESTERDAY TOTAL")
            yesterday_total_label.place(x=55, y=0)
            monthly_total_label = ctk.CTkLabel(monthly_total_frame, text="MONTHLY TOTAL")
            monthly_total_label.place(x=55, y=0)

            total_label_value = ctk.CTkLabel(total_frame, text="..$..")
            total_label_value.place(x=55, y=20)
            total_label_value_increase_or_decrease = ctk.CTkLabel(total_frame)
            total_label_value_increase_or_decrease.place(x=150, y=20)
            yesterday_total_label_value = ctk.CTkLabel(yesterday_total_frame, text="..$..")
            yesterday_total_label_value.place(x=55, y=20)
            monthly_total_label_value = ctk.CTkLabel(monthly_total_frame, text="..$..")
            monthly_total_label_value.place(x=55, y=20)
            monthly_total_label_value_increase_or_decrease = ctk.CTkLabel(monthly_total_frame)
            monthly_total_label_value_increase_or_decrease.place(x=150, y=20)

            c.execute("SELECT COUNT(*) FROM daily_sales_summery WHERE date=?", (search_date,))
            count=c.fetchone()[0]
            row_height=35
            header_height=40
        
            table_height=header_height+(row_height*count)
            new_cordinates=table_height+20
            total_frame.place(x=30, y=new_cordinates)
            yesterday_total_frame.place(x=280, y=new_cordinates)
            monthly_total_frame.place(x=530, y=new_cordinates)

            daily_summery = ctk.CTkLabel(summery_window, text=f"Daily Sales Summery:{search_date}")
            daily_summery.place(x=10, y=0)
            c.execute("SELECT * FROM daily_sales_summery WHERE date=?", (search_date,))
            summery_data = c.fetchall()

            summery_table_data = [["Date", "Sold Items", "Quantity", "Total Value $", "Customer"]] + summery_data
            Daily_summery_table = CTkTable(master=summery_window, values=summery_table_data, colors=["#FFFFFF", "#FFFFFF"],
                                       header_color="#2A8CFF", corner_radius=10)
            Daily_summery_table.place(x=30, y=30)

# the yesterday total
            c.execute("SELECT * FROM daily_sales_summery WHERE date=?", (yesterday,))
            data = c.fetchall()
            if data is not None:
                for j in data:
                    yesterday_total += int(j[3])

            yesterday_total_label_value.configure(text=f"${yesterday_total}")

# the today total
            c.execute("SELECT * FROM daily_sales_summery WHERE date=?", (search_date,))
            data = c.fetchall()
            if data is not None:
                for i in data:
                    total_of_total += int(i[3])
            diference = total_of_total - yesterday_total
            if diference >= 0:
                total_label_value_increase_or_decrease.configure(text=f"+ {diference / 100}%", text_color="green")
            else:
                total_label_value_increase_or_decrease.configure(text=f" {diference / 100}%", text_color="red")
            total_label_value.configure(text=f"${total_of_total}")

# the monthly total
            c.execute("SELECT SUM(total_value) FROM daily_sales_summery WHERE date<=?", (str(search_date),))
            resul = c.fetchone()[0]
            c.execute("SELECT SUM(total_value) FROM daily_sales_summery WHERE date<=?", (str(last_date_of_prev_month),))
            resul_for_prev_month = c.fetchone()[0]

            monthly_total = resul if resul else 0
            prev_month_total = resul_for_prev_month if resul_for_prev_month is not None else 0
            di_of_totals = monthly_total - prev_month_total
            if di_of_totals >= 0:
                monthly_total_label_value_increase_or_decrease.configure(text=f"+ {di_of_totals / 100}%",
                                                                         text_color="green")
            else:
                monthly_total_label_value_increase_or_decrease.configure(text=f" {di_of_totals / 100}%",
                                                                         text_color="red")
            monthly_total_label_value.configure(text=f"${monthly_total}")
    else:
        result = ctypes.windll.user32.MessageBoxW(0,"You must enter a date in'Year-month-date' format!","Reminder", 1)
        print(result)

product_button=ctk.CTkButton(app,text="Products",command=products)
product_button.place(x=10,y=60)
selling_button=ctk.CTkButton(app,text="Sell",command=selling)
selling_button.place(x=10,y=110)
owner_button=ctk.CTkButton(app,text="Your information's",command=owner)
owner_button.place(x=10,y=160)
term_tax_button=ctk.CTkButton(app,text="Terms and taxes",command=terms)
term_tax_button.place(x=10,y=210)
search_sales_button=ctk.CTkButton(app,text="Search a date",command=search_sales)
search_sales_button.place(x=950,y=50)
move_button=ctk.CTkButton(app,text="Move the statics",command=moving)
move_button.place(x=950,y=90)




ctk.set_appearance_mode("light")


app.mainloop()


