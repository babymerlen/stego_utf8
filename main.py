import sys

try:
    from PIL import Image
except ImportError:
    print("Ошибка: требуется Pillow")
    print("Установите: pip install Pillow")
    sys.exit(1)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        from test import run_tests
        run_tests()
    else:
        from app import StegoApp
        app = StegoApp()
        app.mainloop()


if __name__ == "__main__":
    main()