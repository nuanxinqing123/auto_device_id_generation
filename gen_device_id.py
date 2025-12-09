import time
import os
import pandas as pd


def generate_uuidv7_hex():
    """
    生成符合 UUIDv7 标准的 32 位 16 进制字符串。
    前 48 位为毫秒级时间戳，保证了 ID 是随时间递增的。
    后 80 位包含版本号、变体号及随机数，保证了全球唯一性。
    """
    # 1. 获取当前毫秒级时间戳 (48 bits)
    timestamp_ms = int(time.time() * 1000)
    t_bytes = timestamp_ms.to_bytes(6, byteorder='big')

    # 2. 生成随机字节 (10 bytes = 80 bits)
    r_bytes = os.urandom(10)

    # 3. 组合并设置版本位
    b = bytearray(t_bytes + r_bytes)

    # 设置版本号为 7 (UUIDv7) -> 第 7 个字节的高 4 位
    b[6] = (b[6] & 0x0f) | 0x70

    # 设置变体号 -> 第 9 个字节的高 2 位为 10
    b[8] = (b[8] & 0x3f) | 0x80

    # 返回 32 位 hex 字符串
    return b.hex()


def generate_and_save(model_name, count, file_prefix, product_id):
    """
    生成指定型号和数量的数据，并分别保存为 Excel 和 JSON
    """
    columns = [
        '产品ID', '设备名称', '设备标识', '固件版本'
    ]

    data_list = []
    for i in range(count):
        row = {
            '产品ID': product_id,
            '设备名称': f"{model_name}-{i + 1}",
            '设备标识': f"device{generate_uuidv7_hex()}",
            '固件版本': "1.0"
        }
        data_list.append(row)

    # 创建 DataFrame
    df = pd.DataFrame(data_list, columns=columns)

    # 1. 导出 Excel
    excel_file = f"{file_prefix}.xlsx"
    df.to_excel(excel_file, index=False)

    # 2. 导出 JSON
    json_file = f"{file_prefix}.json"
    df.to_json(json_file, orient='records', force_ascii=False, indent=4)

    print(f"[{model_name}] 生成完毕:")
    print(f"  - Excel: {excel_file}")
    print(f"  - JSON : {json_file}")
    print(f"  - 数量 : {len(df)}")
    print("-" * 30)


def main():
    # 任务 1: HT-101Pro-DW(Dicos) - 240台
    generate_and_save(
        model_name="HT-101Pro-DW(Dicos)",
        count=240,
        file_prefix="HT-101Pro-DW_Dicos",
        product_id="02323196"
    )

    # 任务 2: HT-100Pro-DW(Dicos) - 60台
    generate_and_save(
        model_name="HT-100Pro-DW(Dicos)",
        count=60,
        file_prefix="HT-100Pro-DW_Dicos",
        product_id="91054007"
    )


if __name__ == '__main__':
    main()