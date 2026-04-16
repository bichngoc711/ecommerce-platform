 
class ProductNotFoundError(Exception):
    """Raised when product is not found"""
    pass

class CategoryNotFoundError(Exception):
    """Raised when category is not found"""
    pass

class VariantNotFoundError(Exception):
    """Raised when variant is not found"""
    pass

class InvalidProductDataError(Exception):
    """Raised when product data is invalid"""
    pass

class DuplicateSkuError(Exception):
    """Raised when SKU already exists"""
    pass