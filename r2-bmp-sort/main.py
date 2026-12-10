
import argparse
import struct
import sys
import time
import statistics


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument("--bmp", required=True)
    parser.add_argument("--keys", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--bench", type=int)

    return parser.parse_args()


def read_keys(filename):
    with open(filename, "r", encoding="utf-8") as file:
        data = file.read().split()

    if not data:
        raise ValueError("Файл ключей пуст")

    count = int(data[0])

    if count < 0:
        raise ValueError("Количество ключей не может быть отрицательным")

    if len(data) != count + 1:
        raise ValueError("Количество ключей не совпадает с N")

    keys = [int(value) for value in data[1:]]

    return keys


def read_bmp(filename):
    with open(filename, "rb") as file:
        bmp = bytearray(file.read())

    if len(bmp) < 54:
        raise ValueError("BMP-файл слишком короткий")

    if bmp[0:2] != b"BM":
        raise ValueError("Файл не является BMP")

    pixel_offset = struct.unpack_from("<I", bmp, 10)[0]
    dib_size = struct.unpack_from("<I", bmp, 14)[0]

    if dib_size < 40:
        raise ValueError("Неподдерживаемый заголовок BMP")

    if 14 + dib_size > len(bmp):
        raise ValueError("Информационный заголовок BMP повреждён")

    width = struct.unpack_from("<i", bmp, 18)[0]
    height = struct.unpack_from("<i", bmp, 22)[0]

    planes = struct.unpack_from("<H", bmp, 26)[0]
    bit_count = struct.unpack_from("<H", bmp, 28)[0]
    compression = struct.unpack_from("<I", bmp, 30)[0]

    if planes != 1:
        raise ValueError("Некорректное количество цветовых плоскостей")

    if bit_count != 24:
        raise ValueError("Поддерживаются только 24-битные BMP")

    if compression != 0:
        raise ValueError("Поддерживаются только BMP без сжатия")

    if width <= 0 or height == 0:
        raise ValueError("Некорректные размеры изображения")

    if pixel_offset < 14 + dib_size:
        raise ValueError("Некорректное смещение пиксельных данных")

    if pixel_offset > len(bmp):
        raise ValueError("Пиксельные данные находятся за пределами файла")

    abs_height = abs(height)

    row_size = (width * 3 + 3) // 4 * 4

    pixel_data_size = row_size * abs_height

    if pixel_data_size > len(bmp) - pixel_offset:
        raise ValueError("Пиксельные данные BMP повреждены или усечены")

    pixels = []

    for row in range(abs_height):
        row_start = pixel_offset + row * row_size

        for col in range(width):
            pixel_start = row_start + col * 3

            pixel = bmp[pixel_start:pixel_start + 3]

            pixels.append(bytes(pixel))

    return bmp, pixels, width, height, pixel_offset, row_size


def binary_search(records, key, right):
    left = 0

    while left < right:
        mid = (left + right) // 2

        if records[mid][0] <= key:
            left = mid + 1
        else:
            right = mid

    return left


def binary_insertion_sort(records):
    for i in range(1, len(records)):
        current = records[i]

        position = binary_search(records, current[0], i)

        j = i

        while j > position:
            records[j] = records[j - 1]
            j -= 1

        records[position] = current


def write_bmp(filename, bmp, records, width, height,
              pixel_offset, row_size):

    abs_height = abs(height)

    for row in range(abs_height):
        row_start = pixel_offset + row * row_size

        for col in range(width):
            pixel_index = row * width + col

            pixel_start = row_start + col * 3

            pixel = records[pixel_index][1]

            bmp[pixel_start:pixel_start + 3] = pixel

    with open(filename, "wb") as file:
        file.write(bmp)


def main():
    args = parse_args()

    try:
        keys = read_keys(args.keys)

        bmp, pixels, width, height, pixel_offset, row_size = read_bmp(
            args.bmp
        )

        if len(keys) != len(pixels):
            raise ValueError(
                "Количество ключей не совпадает с количеством пикселей"
            )

        original_records = list(zip(keys, pixels))

        if args.bench is not None:
            if args.bench < 1:
                raise ValueError("--bench должен быть не меньше 1")

            times = []

            for _ in range(args.bench):
                records = original_records.copy()

                start = time.perf_counter()

                binary_insertion_sort(records)

                end = time.perf_counter()

                times.append((end - start) * 1000)

            median_time = statistics.median(times)

            print(f"Медиана сортировки: {median_time:.3f} мс")

        else:
            records = original_records.copy()

            binary_insertion_sort(records)

        write_bmp(
            args.out,
            bmp,
            records,
            width,
            height,
            pixel_offset,
            row_size
        )

        print(f"Изображение восстановлено: {args.out}")

    except (OSError, ValueError, struct.error, UnicodeError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
