def apply_stylesheet(app, filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            stylesheet = f.read()
            app.setStyleSheet(stylesheet)
    except FileNotFoundError:
        print(f"Fichier CSS non trouvé: {filepath}")
