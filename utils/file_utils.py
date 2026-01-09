import pandas as pd

def read_excel(path):
    df = pd.read_excel(path)
    return df

def read_csv(path):
    df = pd.read_csv(path)
    return df
