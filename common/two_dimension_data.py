from common.recordlog import logs


def print_table(lst):
    try:
        col_width = [max(len(str(item)) for item in col) for col in zip(*lst)]
        for row in lst:
            row_str = " | ".join(str(item).ljust(width) for item, width in zip(row, col_width))
            logs.info(row_str)
        return row_str
    except Exception as e:
        logs.error(e)
