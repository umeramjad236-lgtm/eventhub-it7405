# EventHub - Event Registration and Management System

IT7405 Web Development with Non-Relational Databases - Individual Project
Student: Umer Ali (202301466)

EventHub lets organisers publish events and lets attendees search for events and register for them. It is built with **Bootstrap 5** (front end), **Django** (server side) and **MongoDB** (non-relational database, accessed through the official `django-mongodb-backend` object-document mapper).

## 1. What you need installed

- Python 3.10 or newer (check with `python --version`)
- MongoDB Community Server 6.0 or newer, running on the default port 27017 (or a free MongoDB Atlas cluster)
- Git
- Optional: `mongosh` (MongoDB Shell) and MongoDB Compass to inspect the data and to run the Task 2 scripts
- An internet connection when you open the site (Bootstrap and Bootstrap Icons load from a CDN)

## 2. Get the code

```
git clone <YOUR-GITHUB-REPOSITORY-URL> eventhub
cd eventhub
```

If you received a ZIP file instead, unzip it and open a terminal inside the `source_code` folder.

## 3. Create and activate a virtual environment

Windows (PowerShell):

```
python -m venv venv
venv\Scripts\Activate.ps1
```

Windows (Command Prompt):

```
python -m venv venv
venv\Scripts\activate.bat
```

macOS / Linux:

```
python3 -m venv venv
source venv/bin/activate
```

## 4. Install the dependencies

```
pip install -r requirements.txt
```

## 5. Start MongoDB

Make sure MongoDB is running locally (on Windows it normally runs as a service; on macOS use `brew services start mongodb-community`; on Linux use `sudo systemctl start mongod`).

To use MongoDB Atlas or a different server, set the connection string before running Django:

```
# Windows PowerShell
$env:MONGODB_URI="mongodb+srv://USER:PASSWORD@CLUSTER.mongodb.net"
# macOS / Linux
export MONGODB_URI="mongodb+srv://USER:PASSWORD@CLUSTER.mongodb.net"
```

The database name defaults to `eventhub` (override with `MONGODB_NAME`).

## 6. Create the collections (migrations)

Run these three commands once, in this order:

```
python manage.py makemigrations admin auth contenttypes
python manage.py makemigrations events
python manage.py migrate
```

The first command generates ObjectId-based migrations for Django's built-in apps into the `mongo_migrations` folder. The second generates the migration for the `events` app. `migrate` then creates the collections and indexes in MongoDB.

## 7. Create accounts and demo data

```
python manage.py createsuperuser
python manage.py seed_demo
```

`seed_demo` adds 12 sample events, three attendees and some registrations. Demo logins created by the command:

- Organiser: `organiser` / `Organiser@123`
- Attendees: `sara`, `ahmed`, `fatima` / `Attendee@123`
- Administrator: the superuser you created above

## 8. Run the application

```
python manage.py runserver
```

Open these addresses in your browser:

- Public site: http://127.0.0.1:8000/
- Organiser dashboard (log in as `organiser`): http://127.0.0.1:8000/organiser/
- Django admin site (log in as your superuser): http://127.0.0.1:8000/admin/

## 9. Try the three main functionalities

- Manage events: log in as `organiser`, open the dashboard, click New event, then Edit or Delete.
- Register for events: log in as `sara`, open an event and click Register now. Events marked "Organiser approval required" create a Pending registration.
- Manage registrations: as `organiser`, open Registrations for an event and Approve or Cancel entries. Attendees can cancel their own bookings under My registrations.

## 10. Run the automated tests

```
python manage.py test events
```

The tests create a temporary `test_eventhub` database and remove it afterwards.

## 11. Task 2 - MongoDB shell scripts (CRUD, index, explain)

The scripts in `docs/mongo/` use a separate database called `eventhub_lab`, so they never touch the application's data. Run them in order:

```
mongosh --file docs/mongo/01_create_and_insert.js
mongosh --file docs/mongo/02_read.js
mongosh --file docs/mongo/03_update.js
mongosh --file docs/mongo/04_delete.js
mongosh --file docs/mongo/05_bulk_seed.js
mongosh --file docs/mongo/06_indexes_and_explain.js
```

If MongoDB is not on localhost, add the connection string, for example `mongosh "mongodb://HOST:27017" --file docs/mongo/01_create_and_insert.js`.

## 12. Project structure

```
eventhub/            project settings, root URLs, WSGI/ASGI
mongo_apps/          app configs giving admin/auth/contenttypes ObjectId keys
mongo_migrations/    generated migrations for those built-in apps
events/              the application: models, forms, views, urls, admin, tests
events/templates/    Django templates (Bootstrap 5)
events/management/   seed_demo management command
templates/           base layout and login / sign-up pages
static/css/          small custom stylesheet
docs/mongo/          mongosh scripts for Task 2
```

## 13. Troubleshooting

- `ServerSelectionTimeoutError`: MongoDB is not running or `MONGODB_URI` is wrong. Start the service and try again.
- `No module named django`: the virtual environment is not active. Repeat step 3.
- The page looks unstyled: Bootstrap loads from a CDN, so check the internet connection.
- `Port is already in use`: run `python manage.py runserver 8001`.
- Errors about `ObjectIdAutoField` or `auth_user` during `migrate`: run the three commands in step 6 again in the exact order shown.
