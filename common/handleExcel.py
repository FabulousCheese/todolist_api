import xlrd
import os

from conf.setting import FILE_PATH
from common.recordlog import logs


class ReadExcel:
    def __init__(self):
        self.data_path = FILE_PATH['EXCEL']
        self.sheet_id = FILE_PATH['SHEET_ID']

    def get_excel_data(self):
        excel_list = []
        try:
            book = xlrd.open_workbook(self.data_path)
            sheet = book.sheet_by_index(0)
            for row_num in range(sheet.nrows):
                if row_num == 0:
                    continue
                excel_list.append(sheet.row_values(row_num))
            return excel_list
        except Exception as e:
            logs.error(e)
