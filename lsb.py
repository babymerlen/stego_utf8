import struct
from typing import Tuple
from PIL import Image


class LSBSteganography:
    """LSB-стеганография для PNG изображений"""

    @staticmethod
    def get_capacity(image_path: str) -> Tuple[int, int]:
        """
        Вычисление вместимости контейнера
        Возвращает: (capacity_bits, capacity_bytes)
        """
        img = Image.open(image_path).convert('RGB')
        width, height = img.size

        # 1 бит на пиксель (LSB синего канала)
        capacity_bits = width * height

        # Вычитаем 32 бита на заголовок длины
        usable_bits = capacity_bits - 32
        capacity_bytes = usable_bits // 8

        return capacity_bits, capacity_bytes

    @staticmethod
    def _bytes_to_bits(data: bytes) -> str:
        """Конвертация байтов в строку битов"""
        return ''.join(f'{byte:08b}' for byte in data)

    @staticmethod
    def _bits_to_bytes(bits: str) -> bytes:
        """Конвертация строки битов в байты"""
        bits = bits[:len(bits) - len(bits) % 8]
        return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))

    @staticmethod
    def hide(cover_path: str, secret_data: bytes, output_path: str,
             cipher = None) -> tuple[int, int]:

        # Открытие контейнера
        img = Image.open(cover_path)

        # Конвертация в RGB если необходимо
        if img.mode != 'RGB':
            img = img.convert('RGB')

        width, height = img.size
        pixels = img.load()

        # Шифрование данных (если задан cipher)
        if cipher:
            encrypted_data = cipher.encrypt(secret_data)
        else:
            encrypted_data = secret_data

        # Формирование payload: [4 байта длины][данные]
        length = len(encrypted_data)
        length_bytes = struct.pack('>I', length)  # Big-endian unsigned int
        payload = length_bytes + encrypted_data

        # Проверка вместимости
        bits_available, bytes_capacity = LSBSteganography.get_capacity(cover_path)
        if len(payload) > bytes_capacity:
            raise ValueError(
                f"Недостаточно места в контейнере. "
                f"Требуется: {len(payload)} байт, доступно: {bytes_capacity} байт"
            )

        # Конвертация payload в биты
        bits = LSBSteganography._bytes_to_bits(payload)

        # Встраивание в LSB синего канала
        bit_index = 0
        for y in range(height):
            for x in range(width):
                if bit_index >= len(bits):
                    break

                r, g, b = pixels[x, y]
                bit = int(bits[bit_index])

                # Модификация LSB синего канала: обнуляем последний бит и записываем свой
                b_new = (b & 0b11111110) | bit
                pixels[x, y] = (r, g, b_new)

                bit_index += 1

            if bit_index >= len(bits):
                break

        # ========== АВТООПРЕДЕЛЕНИЕ ФОРМАТА ==========
        # Определяем формат по расширению выходного файла
        output_path_lower = output_path.lower()

        if output_path_lower.endswith('.png'):
            output_format = 'PNG'
        elif output_path_lower.endswith('.bmp'):
            output_format = 'BMP'
        else:
            # По умолчанию PNG (если расширение не распознано)
            output_format = 'PNG'

        # Сохраняем в определённом формате
        img.save(output_path, format=output_format)
        # =============================================

        return bytes_capacity, len(payload)

    @staticmethod
    def extract(stego_path: str, cipher=None) -> bytes:
        """
        Извлечение данных из стего-изображения

        Args:
            stego_path: путь к стего PNG
            cipher: объект шифра (опционально)

        Returns:
            расшифрованные данные
        """
        img = Image.open(stego_path).convert('RGB')
        pixels = list(img.getdata())

        # Извлечение битов
        bits = []
        for r, g, b in pixels:
            bits.append(str(b & 1))

        # Чтение длины (первые 32 бита)
        length_bits = ''.join(bits[:32])
        length_bytes = LSBSteganography._bits_to_bytes(length_bits)
        length = struct.unpack('>I', length_bytes)[0]

        # Чтение зашифрованных данных
        data_bits = ''.join(bits[32:32 + length * 8])
        encrypted_data = LSBSteganography._bits_to_bytes(data_bits)

        if len(encrypted_data) != length:
            raise ValueError(
                f"Ошибка извлечения: ожидалось {length} байт, "
                f"получено {len(encrypted_data)} байт. Проверьте пароль или целостность контейнера."
            )

        # Дешифрование
        if cipher:
            decrypted_data = cipher.decrypt(encrypted_data)
        else:
            decrypted_data = encrypted_data

        return decrypted_data