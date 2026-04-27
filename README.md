# My Driving School - Blablathon

## Prérequis

- [Python 3.14](https://www.python.org/)

---

## 1. Set up le .venv

Le .venv sert à encapsuler les dépendances et versions des packages pour le projet.

```bash
python -m venv .venv
```

Sous Linix / MacOS :

```bash
source venv/bin/activate
```

Sous Windows :

```bash
.venv\Scripts\activate
```

### 1.1 Installer Django et les dependancies

> on va juste s'assurer d'avoir la dernière vesrion de pip pour ne pas avoir
> de warnings

```bash
python -m pip install --upgrade pip
```

Maintenant que le `.venv` est ok, on passe à Django :

```bash
python -m pip install Django
pip install "django>=5.1" --upgrade
```

Et pour finir la librairie `Pillow` :

```bash
python -m pip install Pillow
```

---

## Lancer l'application

Depuis l'application principale `cd ./blablathon`, lancez la commande

```bash
python manage.py runserver
```

---

## Utiliser les "users" prédefinis

| Noms d'utilisateur | Mots de passe |
| ------------------ | ------------- |
| superuser          | admin1234!    |
| secretary1         | azerty1234!   |
| secretary2         | azerty1234!   |
| instructor1        | azerty1234!   |
| instructor2        | azerty1234!   |
| instructor3        | azerty1234!   |
| user1              | azerty1234!   |
| user2              | azerty1234!   |
