from enum import Enum


class OrderStatus(str, Enum):
    PENDING = "Pending"
    ON_HOLD = "OnHold"
    PENDING_PAYMENT = "PendingPayment"
    CONFIRMED = "Confirmed"
    PROCESSING = "Processing"
    SHIPPED = "Shipped"
    DELIVERED = "Delivered"
    RETURNING = "Returning"
    RETURNED = "Returned"
    REFUNDED = "Refunded"
    CANCELLED = "Cancelled"


class OrderTrigger(str, Enum):
    # Normal flow
    VERIFY_BIOMETRIC = "verify_biometric"         # Pending -> OnHold
    NO_VERIFICATION = "no_verification_needed"    # Pending -> PendingPayment
    PAYMENT_SUCCESS = "payment_success"           # PendingPayment -> Confirmed
    PREPARE_SHIPMENT = "prepare_shipment"         # Confirmed -> Processing
    DISPATCH_ITEM = "dispatch_item"               # Processing -> Shipped
    DELIVER_ITEM = "deliver_item"                 # Shipped -> Delivered

    # Returns
    INITIATE_RETURN = "initiate_return"           # Delivered -> Returning
    RECEIVE_RETURN = "receive_return"             # Returning -> Returned
    PROCESS_REFUND = "process_refund"             # Returned -> Refunded

    # Exceptions & hold
    VERIFICATION_SUCCESS = "verification_success"  # OnHold -> PendingPayment
    VERIFICATION_FAILED = "verification_failed"   # OnHold -> Cancelled
    PAYMENT_FAILED = "payment_failed"             # PendingPayment -> Cancelled
    DELIVERY_ISSUE = "delivery_issue"             # Shipped -> OnHold
    CANCEL_ORDER = "cancel_order"                 # * -> Cancelled
