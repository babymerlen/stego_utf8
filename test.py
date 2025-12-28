"""
Unit-тесты для стеганографической системы
Полное покрытие криптографии, LSB-стеганографии и интеграции
"""

import unittest
import os
from PIL import Image

from cipher import LightweightCipher
from lsb import LSBSteganography


class TestCipher(unittest.TestCase):
    """Тесты криптографического модуля"""

    def test_encrypt_decrypt_symmetry(self):
        """Тест 1: Шифрование → дешифрование = исходные данные"""
        cipher = LightweightCipher("test_password")
        plaintext = b"Hello, World! \xd0\x9f\xd1\x80\xd0\xb8\xd0\xb2\xd0\xb5\xd1\x82, \xd0\xbc\xd0\xb8\xd1\x80! 123"

        encrypted = cipher.encrypt(plaintext)
        decrypted = cipher.decrypt(encrypted)

        self.assertEqual(decrypted, plaintext, "Дешифрование не вернуло исходные данные")

    def test_different_passwords_different_outputs(self):
        """Тест 2: Разные пароли → разные шифртексты"""
        plaintext = b"Secret message"

        cipher1 = LightweightCipher("password1")
        cipher2 = LightweightCipher("password2")

        encrypted1 = cipher1.encrypt(plaintext)
        encrypted2 = cipher2.encrypt(plaintext)

        self.assertNotEqual(encrypted1, encrypted2, "Разные пароли дали одинаковый шифртекст")

    def test_same_password_deterministic(self):
        """Тест 3: Один пароль → детерминированный результат"""
        plaintext = b"Test data"

        cipher1 = LightweightCipher("fixed_password")
        cipher2 = LightweightCipher("fixed_password")

        encrypted1 = cipher1.encrypt(plaintext)
        encrypted2 = cipher2.encrypt(plaintext)

        self.assertEqual(encrypted1, encrypted2, "Один пароль дал разные результаты")

    def test_empty_plaintext(self):
        """Тест 4: Шифрование пустых данных"""
        cipher = LightweightCipher("password")
        plaintext = b""

        encrypted = cipher.encrypt(plaintext)
        decrypted = cipher.decrypt(encrypted)

        self.assertEqual(decrypted, plaintext)
        self.assertEqual(len(encrypted), 0)

    def test_long_plaintext(self):
        """Тест 5: Шифрование больших данных (1 КБ)"""
        cipher = LightweightCipher("password")
        plaintext = b"A" * 1024

        encrypted = cipher.encrypt(plaintext)
        decrypted = cipher.decrypt(encrypted)

        self.assertEqual(len(encrypted), 1024)
        self.assertEqual(decrypted, plaintext)

    def test_special_characters(self):
        """Тест 6: Шифрование специальных символов и бинарных данных"""
        cipher = LightweightCipher("special_pwd")
        plaintext = b"\x00\xff\x01\xfe\x7f\x80\xaa\x55"

        encrypted = cipher.encrypt(plaintext)
        decrypted = cipher.decrypt(encrypted)

        self.assertEqual(decrypted, plaintext)


class TestLSB(unittest.TestCase):
    """Тесты LSB-стеганографии"""

    @classmethod
    def setUpClass(cls):
        """Создание тестовых изображений перед всеми тестами"""
        cls.test_png_path = 'test_container.png'
        cls.test_bmp_path = 'test_container.bmp'

        # PNG контейнер 100x100
        test_img = Image.new('RGB', (100, 100), color='blue')
        test_img.save(cls.test_png_path)

        # BMP контейнер 100x100
        test_img.save(cls.test_bmp_path, format='BMP')

    @classmethod
    def tearDownClass(cls):
        """Удаление тестовых файлов после всех тестов"""
        files = [
            cls.test_png_path, cls.test_bmp_path,
            'test_stego.png', 'test_stego.bmp',
            'test_secret.txt', 'test_extracted.txt',
            'small_test.png', 'int_test_container.png',
            'int_test_secret.txt', 'int_test_stego.png',
            'int_test_output.txt'
        ]
        for f in files:
            if os.path.exists(f):
                os.remove(f)

    def test_capacity_calculation(self):
        """Тест 7: Правильный расчёт вместимости"""
        bits, bytes_cap = LSBSteganography.get_capacity(self.test_png_path)

        expected_bits = 100 * 100  # 10000 пикселей
        expected_bytes = (expected_bits - 32) // 8  # Вычитаем заголовок

        self.assertEqual(bits, expected_bits)
        self.assertEqual(bytes_cap, expected_bytes)

    def test_bytes_to_bits_conversion(self):
        """Тест 8: Конвертация байты → биты"""
        data = b"AB"  # ASCII: 65, 66
        bits = LSBSteganography._bytes_to_bits(data)

        expected = "0100000101000010"  # 01000001 (A) + 01000010 (B)
        self.assertEqual(bits, expected)

    def test_bits_to_bytes_conversion(self):
        """Тест 9: Конвертация биты → байты"""
        bits = "0100000101000010"
        data = LSBSteganography._bits_to_bytes(bits)

        expected = b"AB"
        self.assertEqual(data, expected)

    def test_round_trip_conversion(self):
        """Тест 10: Байты → биты → байты (круговая конвертация)"""
        original = b"Test123!@#"
        bits = LSBSteganography._bytes_to_bits(original)
        recovered = LSBSteganography._bits_to_bytes(bits)

        self.assertEqual(recovered, original)

    def test_hide_and_extract_without_encryption(self):
        """Тест 11: Сокрытие и извлечение без шифрования"""
        secret = b"Secret message without encryption"

        # Сокрытие
        cap, used = LSBSteganography.hide(
            self.test_png_path,
            secret,
            'test_stego.png',
            cipher=None
        )

        # Проверка файла
        self.assertTrue(os.path.exists('test_stego.png'))

        # Извлечение
        extracted = LSBSteganography.extract('test_stego.png', cipher=None)

        self.assertEqual(extracted, secret)
        self.assertGreater(cap, used)

    def test_hide_and_extract_with_encryption(self):
        """Тест 12: Полный цикл с шифрованием"""
        secret = b"Encrypted secret message"
        password = "secure_password_123"

        # Сокрытие
        cipher_enc = LightweightCipher(password)
        LSBSteganography.hide(
            self.test_png_path,
            secret,
            'test_stego.png',
            cipher_enc
        )

        # Извлечение
        cipher_dec = LightweightCipher(password)
        extracted = LSBSteganography.extract('test_stego.png', cipher_dec)

        self.assertEqual(extracted, secret)

    def test_wrong_password_fails(self):
        """Тест 13: Неверный пароль → ошибка дешифрования"""
        secret = b"Secret"

        # Сокрытие с паролем
        cipher_enc = LightweightCipher("correct_password")
        LSBSteganography.hide(
            self.test_png_path,
            secret,
            'test_stego.png',
            cipher_enc
        )

        # Попытка извлечь с неверным паролем
        cipher_wrong = LightweightCipher("wrong_password")
        extracted = LSBSteganography.extract('test_stego.png', cipher_wrong)

        # Должно быть не равно исходному (мусор после дешифрования)
        self.assertNotEqual(extracted, secret)

    def test_capacity_overflow(self):
        """Тест 14: Превышение вместимости → ошибка"""
        # Создаём маленькое изображение 10×10
        small_img = Image.new('RGB', (10, 10), color='red')
        small_img.save('small_test.png')

        # Пытаемся встроить больше данных, чем вмещается
        bits, cap = LSBSteganography.get_capacity('small_test.png')
        too_large_secret = b"A" * (cap + 100)  # Больше вместимости

        with self.assertRaises(ValueError) as context:
            LSBSteganography.hide(
                'small_test.png',
                too_large_secret,
                'test_stego.png'
            )

        self.assertIn("Недостаточно места", str(context.exception))

    def test_utf8_text(self):
        """Тест 15: Поддержка UTF-8 текста (кириллица, эмодзи)"""
        secret_text = "Привет, мир! 🔒🎉"
        secret_bytes = secret_text.encode('utf-8')

        cipher = LightweightCipher("пароль")
        LSBSteganography.hide(
            self.test_png_path,
            secret_bytes,
            'test_stego.png',
            cipher
        )

        extracted = LSBSteganography.extract('test_stego.png', cipher)
        extracted_text = extracted.decode('utf-8')

        self.assertEqual(extracted_text, secret_text)

    def test_bmp_container(self):
        """Тест 16: Работа с BMP контейнером"""
        secret = b"Test message in BMP format"
        password = "bmp_password"

        # Сокрытие в BMP
        cipher_enc = LightweightCipher(password)
        LSBSteganography.hide(
            self.test_bmp_path,
            secret,
            'test_stego.bmp',
            cipher_enc
        )

        # Проверка формата выходного файла
        self.assertTrue(os.path.exists('test_stego.bmp'))

        # Извлечение из BMP
        cipher_dec = LightweightCipher(password)
        extracted = LSBSteganography.extract('test_stego.bmp', cipher_dec)

        self.assertEqual(extracted, secret)

    def test_png_to_bmp_conversion(self):
        """Тест 17: Контейнер PNG → вывод BMP"""
        secret = b"PNG to BMP conversion test"

        # Сохраняем в BMP формат
        LSBSteganography.hide(self.test_png_path, secret, 'test_stego.bmp', cipher=None)

        # Проверяем, что файл действительно BMP
        with Image.open('test_stego.bmp') as img:
            self.assertEqual(img.format, 'BMP')

        # Извлекаем и проверяем данные
        extracted = LSBSteganography.extract('test_stego.bmp', cipher=None)
        self.assertEqual(extracted, secret)

    def test_large_message(self):
        """Тест 18: Встраивание сообщения среднего размера (500 байт)"""
        secret = b"X" * 500

        cap, used = LSBSteganography.hide(
            self.test_png_path,
            secret,
            'test_stego.png',
            cipher=None
        )

        extracted = LSBSteganography.extract('test_stego.png', cipher=None)

        self.assertEqual(len(extracted), 500)
        self.assertEqual(extracted, secret)
        self.assertLess(used / cap, 0.5)  # Использовано менее 50% вместимости



def run_all_tests():
    """Запуск всех тестов с подробным выводом"""
    # Создание test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Добавление всех тестовых классов
    suite.addTests(loader.loadTestsFromTestCase(TestCipher))
    suite.addTests(loader.loadTestsFromTestCase(TestLSB))

    # Запуск с подробным выводом
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Вывод статистики
    print("\n" + "=" * 70)
    print("ИТОГИ ТЕСТИРОВАНИЯ")
    print("=" * 70)
    print(f"Всего тестов: {result.testsRun}")
    print(f"✅ Успешно: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"❌ Провалено: {len(result.failures)}")
    print(f"⚠️  Ошибки: {len(result.errors)}")
    print("=" * 70)

    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
