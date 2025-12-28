import struct
from typing import Tuple
from PIL import Image


class LSBSteganography:
    @staticmethod
    def get_capacity(image_path: str) -> Tuple[int, int]:
        img = Image.open(image_path).convert('RGB')
        width, height = img.size
        capacity_bits = width * height
        usable_bits = capacity_bits - 32
        capacity_bytes = usable_bits // 8

        return capacity_bits, capacity_bytes

    @staticmethod
    def _bytes_to_bits(data: bytes) -> str:
        return ''.join(f'{byte:08b}' for byte in data)

    @staticmethod
    def _bits_to_bytes(bits: str) -> bytes:
        bits = bits[:len(bits) - len(bits) % 8]
        return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))

    @staticmethod
    def hide(cover_path: str, secret_data: bytes, output_path: str,
             cipher = None) -> tuple[int, int]:

        img = Image.open(cover_path)
        if img.mode != 'RGB':
            img = img.convert('RGB')

        width, height = img.size
        pixels = img.load()
        if cipher:
            encrypted_data = cipher.encrypt(secret_data)
        else:
            encrypted_data = secret_data
        length = len(encrypted_data)
        length_bytes = struct.pack('>I', length)
        payload = length_bytes + encrypted_data
        bits_available, bytes_capacity = LSBSteganography.get_capacity(cover_path)
        if len(payload) > bytes_capacity:
            raise ValueError(
                f"Недостаточно места в контейнере. "
                f"Требуется: {len(payload)} байт, доступно: {bytes_capacity} байт"
            )

        bits = LSBSteganography._bytes_to_bits(payload)
        bit_index = 0
        for y in range(height):
            for x in range(width):
                if bit_index >= len(bits):
                    break
                r, g, b = pixels[x, y]
                bit = int(bits[bit_index])
                b_new = (b & 0b11111110) | bit
                pixels[x, y] = (r, g, b_new)

                bit_index += 1

            if bit_index >= len(bits):
                break


        output_path_lower = output_path.lower()

        if output_path_lower.endswith('.png'):
            output_format = 'PNG'
        elif output_path_lower.endswith('.bmp'):
            output_format = 'BMP'
        else:
            output_format = 'PNG'

        img.save(output_path, format=output_format)

        return bytes_capacity, len(payload)

    @staticmethod
    def extract(stego_path: str, cipher=None) -> bytes:
        img = Image.open(stego_path).convert('RGB')
        pixels = list(img.getdata())
        bits = []
        for r, g, b in pixels:
            bits.append(str(b & 1))
        length_bits = ''.join(bits[:32])
        length_bytes = LSBSteganography._bits_to_bytes(length_bits)
        length = struct.unpack('>I', length_bytes)[0]
        data_bits = ''.join(bits[32:32 + length * 8])
        encrypted_data = LSBSteganography._bits_to_bytes(data_bits)
        if len(encrypted_data) != length:
            raise ValueError(
                f"Ошибка извлечения: ожидалось {length} байт, "
                f"получено {len(encrypted_data)} байт. Проверьте пароль или целостность контейнера."
            )
        if cipher:
            decrypted_data = cipher.decrypt(encrypted_data)
        else:
            decrypted_data = encrypted_data

        return decrypted_data