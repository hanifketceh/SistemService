from ui.dashboard import create_app


def main():
    app = create_app()
    app.run(host='127.0.0.1', port=5000, debug=False)


if __name__ == "__main__":
    main()
