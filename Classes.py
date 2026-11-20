import datetime
class product:
    def __init__(self,name,price,quantity):
        self.name=name
        self.price=price
        self.quantity=quantity

product_list=[product("pen",10,12),product("Book",10,13)]
inventory=[]
for x in product_list:
    inventory.append(x)


class customer:
    def __init__(self,name,phone,address):
        self.name=name
        self.phone=phone
        self.address=address

    def show(self):
        print("Name:",self.name,"Phone:",self.phone)

customer_list=[customer("max","+94771234567",f"No.237 Ehetugaswewa welioya"),customer("john","+94781234567",f"No.237 Ehetugaswewa welioya")]


class Daily_summery:
    def __init__(self,Date,sold_item,Quantity,Total_value):
        self.Date=Date
        self.sold_item=sold_item
        self.Quantity=Quantity
        self.Total_value=Total_value