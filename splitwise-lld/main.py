from group import Group
from split_strategy import EqualSplit, ExactSplit, PercentSplit
from user import User


def show_balances(group: Group) -> None:
    for user, balance in group.balances().items():
        if balance > 0:
            print(f"{user.name} gets back Rs {balance}")
        elif balance < 0:
            print(f"{user.name} owes Rs {-balance}")
        else:
            print(f"{user.name} is settled")


def main() -> None:
    asha, ravi, meena = User("Asha"), User("Ravi"), User("Meena")
    friends = [asha, ravi, meena]
    trip = Group("Goa trip", friends)

    trip.add_expense("Hotel", 3000, asha, friends, EqualSplit())
    trip.add_expense("Dinner", 900, ravi, friends, ExactSplit([400, 300, 200]))
    trip.add_expense("Taxi", 500, meena, friends, PercentSplit([50, 30, 20]))
    show_balances(trip)

    print("\nTo settle:")
    for payment in trip.suggest_payments():
        sender, receiver = payment.sender, payment.receiver
        print(f"{sender.name} pays {receiver.name} Rs {payment.amount}")
        trip.record_payment(sender, receiver, payment.amount)

    print("\nAfter paying:")
    show_balances(trip)


if __name__ == "__main__":
    main()
