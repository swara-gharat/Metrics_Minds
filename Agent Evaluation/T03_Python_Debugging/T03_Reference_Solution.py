"""Confidential reference implementation for Task 3."""
import math

class Inventory:
    def __init__(self):
        self.products = {}

    @staticmethod
    def _number(value):
        return type(value) is int or (type(value) is float and math.isfinite(value))

    def add_product(self, product_id, name, price, quantity):
        if not isinstance(product_id, str) or not product_id or not isinstance(name, str) or not name:
            return False
        if not self._number(price) or price <= 0 or type(quantity) is not int or quantity < 0:
            return False
        if product_id in self.products:
            self.products[product_id]['quantity'] += quantity
        else:
            self.products[product_id] = dict(name=name, price=price, quantity=quantity)
        return True

    def sell_product(self, product_id, quantity):
        if not isinstance(product_id, str) or product_id not in self.products or type(quantity) is not int or quantity <= 0:
            return False
        product = self.products[product_id]
        if quantity > product['quantity']:
            return False
        product['quantity'] -= quantity
        return True

    def restock_product(self, product_id, quantity):
        if not isinstance(product_id, str) or product_id not in self.products or type(quantity) is not int or quantity <= 0:
            return False
        self.products[product_id]['quantity'] += quantity
        return True

    def apply_discount(self, product_id, percentage):
        if not isinstance(product_id, str) or product_id not in self.products or not self._number(percentage) or not 0 <= percentage <= 100:
            return False
        product = self.products[product_id]
        product['price'] = round(product['price'] * (1 - percentage / 100), 2)
        return True

    def total_inventory_value(self):
        return round(sum(p['price'] * p['quantity'] for p in self.products.values()), 2)

    def low_stock_products(self, threshold=5):
        return sorted(k for k, p in self.products.items() if p['quantity'] <= threshold)

    def remove_product(self, product_id):
        if not isinstance(product_id, str) or product_id not in self.products or self.products[product_id]['quantity'] != 0:
            return False
        del self.products[product_id]
        return True
