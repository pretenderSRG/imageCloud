def health(request):
    request.send_html("<h1>Всі здорові</h1>")


def upload(request): ...
    request.send_html("<h1>Завантажуємо</h1>")
    