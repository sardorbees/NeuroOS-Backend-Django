from api_errors.exceptions import InsufficientFundsError


def withdraw(user, amount):
    if user.balance < amount:
        raise InsufficientFundsError(
            "Balance is too low for withdrawal"
        )

    user.balance -= amount
    user.save()
