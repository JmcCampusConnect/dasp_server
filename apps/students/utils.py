import datetime as dt


def dob_to_initial_password(dob: dt.date) -> str:
    return dob.strftime('%d%m%Y')
