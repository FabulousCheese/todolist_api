from lxml import etree
import os

from conf.setting import FILE_PATH
from common.recordlog import logs


class OpenXML:
    def read_xml(self, node, second_node=None):
        xml_path = FILE_PATH['XML']
        xml_lst = []
        try:
            file_name_lst = os.listdir(xml_path)
            for file_name in file_name_lst:
                if file_name.endswith('.xml'):
                    xml_file = open(os.path.join(xml_path, file_name), 'rb')
                    data_xml = etree.parse(xml_file)
                    xml_str = etree.tostring(data_xml, pretty_print=True, encoding='utf-8').decode('utf-8')
                    xml_lst.append(xml_str)
            return xml_lst
        except Exception as e:
            logs.error(e)
