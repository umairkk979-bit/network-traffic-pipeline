from processing.aggregate import DAY_ORDER


def test_monday_is_first():
    assert DAY_ORDER["Monday"] == 1


def test_friday_is_last():
    assert DAY_ORDER["Friday"] == 5


def test_weekday_order():
    assert list(DAY_ORDER.keys()) == [
        "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"
    ]


def test_all_weekdays_present():
    assert len(DAY_ORDER) == 5
