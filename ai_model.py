from datetime import date, datetime


def analyze_expiry(expiry_date):

    today = date.today()

    if expiry_date is None:
        return None, "Unknown"

    # Convert string into date
    if isinstance(expiry_date, str):

        try:
            expiry_date = datetime.strptime(
                expiry_date, "%Y-%m-%d"
            ).date()

        except ValueError:

            try:
                expiry_date = datetime.strptime(
                    expiry_date, "%d/%m/%Y"
                ).date()

            except ValueError:
                return None, "Unknown"

    # Convert datetime into date
    elif isinstance(expiry_date, datetime):
        expiry_date = expiry_date.date()

    days_left = (expiry_date - today).days

    if days_left < 0:
        status = "Expired"

    elif days_left <= 30:
        status = "Expiring Soon"

    else:
        status = "Safe"

    return days_left, status


def analyze_stock(current_stock, predicted_demand):

    if current_stock < predicted_demand:
        return "Low Stock Risk", "Restock"

    elif current_stock <= predicted_demand * 1.2:
        return "Monitor", "Monitor"

    else:
        return "Sufficient", "No Action"


def generate_insight(
    product_name,
    current_stock,
    predicted_demand,
    expiry_status,
    days_left
):

    if expiry_status == "Expired":

        return (
            f"{product_name} has expired and should be checked immediately."
        )

    elif expiry_status == "Expiring Soon":

        return (
            f"{product_name} will expire in {days_left} day(s)."
        )

    elif current_stock < predicted_demand:

        return (
            f"{product_name} may require restocking because "
            f"predicted demand is higher than current stock."
        )

    else:

        return (
            f"{product_name} has sufficient stock based on "
            f"predicted demand."
        )