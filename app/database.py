import json

with open("data/orders.json",'r') as file:
    orders = json.load(file)

def get_order_by_id(order_id):
    for order in orders:
        if order["order_id"] == order_id:
                return order
    return None


def get_order_by_customer(order_id,customer_id):
    for order in orders:
        if order["order_id"] == order_id and order["customer_id"] == customer_id:
            return order
        
    return None


# Load customer data

with open("data/customers.json", "r") as file:
    customers = json.load(file)


def get_customer_by_email(email):
    for customer in customers:
        if customer["email"] == email:
            return customer

    return None


def cancel_order(order_id, customer_id):

    for order in orders:
        if order["order_id"] == order_id and order["customer_id"] == customer_id:

            if order["status"] != "Processing":
                return "not_allowed"

            order["status"] = "Cancelled"
            with open("data/orders.json", "w") as file:
                json.dump(orders, file, indent=4)
            
            return "success"

    return None


def request_return(order_id, customer_id):

    for order in orders:

        if order["order_id"] == order_id and order["customer_id"] == customer_id:

            if order["status"] != "Delivered":
                return "not_allowed"

            order["status"] = "Return Requested"

            with open("data/orders.json", "w") as file:
                json.dump(orders, file, indent=4)

            return "success"

    return None



# Load refund data

with open("data/refunds.json", "r") as file:
    refunds = json.load(file)


def create_refund(order_id, customer_id):

    for order in orders:

        if order["order_id"] == order_id and order["customer_id"] == customer_id:

            if order["status"] != "Return Requested":
                return "not_allowed"

            # Prevent duplicate refund requests
            for refund in refunds:
                if refund["order_id"] == order_id:
                    return "already_exists"

            refund = {
                "refund_id": len(refunds) + 1,
                "order_id": order_id,
                "customer_id": customer_id,
                "amount": order["total_amount"],
                "status": "Refund Initiated"
            }

            refunds.append(refund)

            with open("data/refunds.json", "w") as file:
                json.dump(refunds, file, indent=4)

            order["status"] = "Refund Initiated"

            with open("data/orders.json", "w") as file:
                json.dump(orders, file, indent=4)

            return refund

    return None


def get_refund_by_order(order_id, customer_id):

    for refund in refunds:
        if refund["order_id"] == order_id and refund["customer_id"] == customer_id:
            return refund

    return None
# print(get_order_by_customer(101,1))
# print(get_order_by_customer(101,2))
# print(get_order_by_customer(102,2))
# print(get_order_by_customer(999,1))
