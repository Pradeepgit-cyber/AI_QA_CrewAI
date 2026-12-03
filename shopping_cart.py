class ShoppingCart:

    def __init__(self):
        self.cart = {}

    def add_product(self, product, quantity=1):

        if quantity < 1:
            raise ValueError("Quantity must be positive")

        self.cart[product] = self.cart.get(product, 0) + quantity

    def update_quantity(self, product, quantity):

        if product not in self.cart:
            raise ValueError("Product not found")

        if quantity < 1:
            raise ValueError("Quantity must be positive")

        self.cart[product] = quantity

    def checkout(self):

        if not self.cart:
            return "Checkout not allowed: Cart is empty"

        return "Checkout successful"