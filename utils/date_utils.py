from datetime import datetime, timedelta

def get_offset_date(offset):
    return (datetime.now() + timedelta(days=offset)).strftime('%Y-%m-%d')


def get_timestamp():
    return datetime.now().strftime("%d/%m/%Y %H.%M")