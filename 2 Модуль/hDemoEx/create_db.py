import sqlite3
import pandas as pd

cxn = sqlite3.connect('demo.db')

try:
    wb_user = pd.read_excel('user_import.xlsx', sheet_name='Лист1')
    wb_user.index = wb_user.index + 1
    wb_user.to_sql(name='User', con=cxn, if_exists='replace', index=True)
    
    wb_tovar = pd.read_excel('Tovar.xlsx', sheet_name='Лист1')
    wb_tovar.index = wb_tovar.index + 1
    wb_tovar.to_sql(name='Tovar', con=cxn, if_exists='replace', index=True)
    
    wb_zakaz = pd.read_excel('Заказ_import.xlsx', sheet_name='Лист1')
    wb_zakaz.to_sql(name='Zakaz', con=cxn, if_exists='replace', index=False)


    wb_pvz = pd.read_excel('Пункты_выдачи_import.xlsx', sheet_name='Лист1', header=None)
    wb_pvz.columns = ['Индекс, Город, Улица, Дом']
    

    split_data = wb_pvz['Индекс, Город, Улица, Дом'].str.split(', ', expand=True)
    split_data.columns = ['Индекс', 'Город', 'Улица', 'Дом']
    split_data.index = split_data.index + 1

    split_data.to_sql(name='PVZ', con=cxn, if_exists='replace', index=True)

finally:
    cxn.commit()
    cxn.close()