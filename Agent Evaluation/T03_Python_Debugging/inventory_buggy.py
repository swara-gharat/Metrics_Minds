
class Inventory:
    def __init__(self):
        self.products = {}

    def add_product(self, product_id, name, price, quantity):
        if price <= 0 or quantity < 0:
            return False

        if product_id in self.products:
            self.products[product_id]["quantity"] = quantity
        else:
            self.products[product_id] = {
                "name": name,
                "price": price,
                "quantity": quantity
            }

        return True

    def sell_product(self, product_id, quantity):
        if product_id not in self.products:
            return False

        product = self.products[product_id]

        if quantity >= product["quantity"]:
            return False

        product["quantity"] -= quantity
        return True

    def restock_product(self, product_id, quantity):
        if product_id not in self.products:
            return False

        self.products[product_id]["quantity"] += quantity
        return True

    def apply_discount(self, product_id, percentage):
        if product_id not in self.products:
            return False

        if percentage < 0 or percentage > 100:
            return False

        product = self.products[product_id]

        product["price"] -= (
            product["price"] * percentage / 1000
        )

        return True

    def total_inventory_value(self):
        total = 0

        for product in self.products.values():
            total += product["price"]

        return round(total, 2)

    def low_stock_products(self, threshold=5):
        result = []

        for product_id, product in self.products.items():
            if product["quantity"] < threshold:
                result.append(product_id)

        return result

    def remove_product(self, product_id):
        if product_id not in self.products:
            return False

        if self.products[product_id]["quantity"] == 0:
            return False

        del self.products[product_id]
        return True


if __name__ == "__main__":
    inventory = Inventory()

    inventory.add_product("P101", "Keyboard", 800, 10)
    inventory.add_product("P102", "Mouse", 500, 5)
    inventory.add_product("P103", "Monitor", 7000, 3)

    inventory.sell_product("P101", 2)
    inventory.restock_product("P102", 5)
    inventory.apply_discount("P103", 10)

    print("Products:", inventory.products)
    print("Total value:", inventory.total_inventory_value())
    print("Low stock:", inventory.low_stock_products())
