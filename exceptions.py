"""Custom exceptions used by the UNIMAS Food Court system."""
class FoodCourtError(Exception):
    """Base exception for expected food court errors."""
    def __init__(self, message): super().__init__(message)

class ValidationError(FoodCourtError):
    """Raised when user input or object data is invalid."""
    def __init__(self, message): super().__init__(message)

class AvailabilityError(FoodCourtError):
    """Raised when a menu item is unavailable."""
    def __init__(self, message): super().__init__(message)

class PaymentError(FoodCourtError):
    """Raised when a payment cannot be completed."""
    def __init__(self, message): super().__init__(message)
