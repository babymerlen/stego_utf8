import sys

try:
    from PIL import Image
except ImportError:
    print("Ошибка: требуется Pillow")
    print("Установите: pip install Pillow")
    sys.exit(1)


def main():
    from app import StegoApp
    app = StegoApp()
    app.mainloop()


if __name__ == "__main__":
    main()