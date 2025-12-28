class LightweightCipher:
    """
    Простой поточный шифр на основе псевдослучайного генератора
    Использует только базовые операции Python
    """

    def __init__(self, key: str):
        """
        key: пароль (строка)
        """
        self.key = key.encode('utf-8')
        # Инициализация генератора из пароля
        self.seed = self._hash_password(self.key)

    def _hash_password(self, password: bytes) -> int:
        """
        Простая хеш-функция для превращения пароля в число
        Использует только арифметические операции
        """
        h = 5381  # Начальное значение (простое число)
        for byte in password:
            # DJB2 hash: h = h * 33 + byte
            h = ((h << 5) + h) + byte  # h * 33 = h * 32 + h
            h &= 0xFFFFFFFF  # Ограничиваем 32 битами
        return h

    def _prng(self, state: int) -> tuple:
        """
        Псевдослучайный генератор (Linear Congruential Generator)
        Формула: new_state = (a * state + c) mod m
        """
        a = 1664525
        c = 1013904223
        m = 0x100000000  # 2^32

        new_state = (a * state + c) % m
        # Возвращаем младший байт как псевдослучайное число
        random_byte = new_state & 0xFF
        return random_byte, new_state

    def _generate_keystream(self, length: int) -> bytes:
        """
        Генерация ключевого потока нужной длины
        """
        keystream = []
        state = self.seed

        for _ in range(length):
            byte, state = self._prng(state)
            keystream.append(byte)

        return bytes(keystream)

    def encrypt(self, plaintext: bytes) -> bytes:
        """Шифрование данных"""
        keystream = self._generate_keystream(len(plaintext))

        # XOR побайтно
        ciphertext = bytes(p ^ k for p, k in zip(plaintext, keystream))
        return ciphertext

    def decrypt(self, ciphertext: bytes) -> bytes:
        """Дешифрование (идентично шифрованию для поточного шифра)"""
        return self.encrypt(ciphertext)