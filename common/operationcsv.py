import os
import csv


def read_csv(filename, key):
    """
    :param filename: csv文件名
    :param key: csv文件中的字段名
    :return: list
    """
    with open(filename, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        datas = []
        for row in reader:
            data = row[key]
            datas.append(data)
        return datas
