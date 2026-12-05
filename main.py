from ui.dashboard import create_app


def main():
    """Membuat aplikasi dan menjalankan server lokal."""
    app = create_app()
    app.run(host='127.0.0.1', port=5001, debug=False)


if __name__ == "__main__":
    main()
