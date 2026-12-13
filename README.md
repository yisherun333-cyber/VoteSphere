# VoteSphere — CS50W Capstone

VoteSphere is a responsive public-opinion and decision-making platform. Users can create structured polls, participate in different voting methods, inspect visual results, and discuss the question attached to a poll. The application is designed around the lifecycle of a decision: framing a question, collecting structured responses, understanding the distribution of opinions, and keeping a focused discussion connected to the result.

## Distinctiveness and Complexity

VoteSphere is distinct from the earlier CS50W projects because its central purpose is not social networking, e-commerce, a wiki, or an email client. It is a structured polling and decision-support application. Users do not follow one another, build social feeds, or exchange private messages. Instead, the main objects are polls, answer options, votes, ranked selections, result summaries, and moderation reports. Discussion is attached to a specific poll so that comments provide context for a decision rather than becoming a general-purpose social network.

The application is more complex than a simple poll form because it supports three voting methods: single-choice, multiple-choice, and ranked-choice voting. Each method has different validation rules. Single-choice voting accepts exactly one option, multiple-choice voting accepts a set of valid options, and ranked-choice voting stores an explicit order for the selected options. The server validates every submitted option against the poll's own option set. It also checks that ranked positions are unique and consecutive. These checks are performed on the server rather than trusting browser-side JavaScript.

Vote integrity is an important part of the design. A vote belongs to one authenticated user and one poll. A database uniqueness constraint prevents the same user from creating multiple vote records for the same poll. A second uniqueness constraint prevents the same option from being selected twice in one vote. The vote and its selections are saved inside a database transaction, so the application does not intentionally leave a partially saved vote. The view also handles a database integrity error in case two requests attempt to create a vote at nearly the same time.

The data model contains several related entities. A category organizes polls. A poll belongs to its creator and category. Each poll has multiple options. A vote connects a user to a poll, while vote selections connect that vote to the chosen options and, when appropriate, their ranking positions. Comments belong to a poll and an author. Bookmarks connect users to polls they want to revisit. Reports record moderation concerns, and notifications inform poll creators about new votes or comments. These relationships create a meaningful relational database design rather than storing everything in one table.

The results page calculates the number of selections for each option and the percentage of total votes represented by each option. It also renders a JavaScript-powered Chart.js visualization. The interface includes search, category filtering, sorting by newest or popularity, a user dashboard, voting history, bookmarks, contextual discussion, poll closing, and reporting. Polls can have a closing date, and the server stops accepting votes after that date even if the poll's stored status has not yet been manually changed. Public and unlisted visibility options provide different discovery behavior.

JavaScript is used for responsive navigation, confirmation before closing a poll, ranked-choice input validation, and interactive result charts. Django handles authentication, authorization, form validation, database operations, routing, and server-side vote integrity. The design is mobile-responsive and uses a custom stylesheet rather than relying on a prebuilt application template.

## Files and folders

- `manage.py`: Django command-line entry point.
- `requirements.txt`: Python dependencies required to run the application.
- `.gitignore`: Excludes local databases, Python cache files, virtual environments, and generated files from Git.
- `config/settings.py`: Project settings, installed applications, middleware, templates, database, timezone, and static-file configuration.
- `config/urls.py`: Root URL configuration, including the admin and polls application.
- `config/asgi.py` and `config/wsgi.py`: ASGI and WSGI application entry points.
- `polls/models.py`: Database models for categories, polls, options, votes, selections, comments, bookmarks, reports, and notifications.
- `polls/forms.py`: Server-side forms and validation for poll creation, comments, and reports.
- `polls/views.py`: Application logic for the homepage, poll discovery, creation, voting, results, comments, bookmarks, reports, dashboard, and notifications.
- `polls/urls.py`: URL patterns for the polling application.
- `polls/admin.py`: Django administration configuration for managing polls and related records.
- `polls/tests.py`: Automated tests for homepage access, poll details, login requirements, and vote integrity.
- `templates/base.html`: Shared layout, navigation, messages, and footer.
- `templates/polls/`: Homepage, poll discovery, poll creation, poll details, dashboard, notifications, and reusable poll cards.
- `templates/registration/`: Login and registration pages.
- `static/css/style.css`: Responsive visual design and layout.
- `static/js/app.js`: Client-side navigation and interaction behavior.
- `db.sqlite3`: Created locally after database migrations; it is intentionally excluded from Git.

## How to run the application

1. Install Python and Django. From the project directory, run `python -m pip install -r requirements.txt`.
2. Create the database tables with `python manage.py makemigrations polls` followed by `python manage.py migrate`.
3. Create an administrator account with `python manage.py createsuperuser`.
4. Add categories in the Django admin at `/admin/`. Example categories include Education, Technology, Science, Sports, and Society.
5. Start the development server with `python manage.py runserver 0.0.0.0:8000`.
6. Open `http://127.0.0.1:8000/` in the browser on the same device. When testing from another device on the same network, use the development device's local IP address and configure `ALLOWED_HOSTS` appropriately.

The development server is intended for local development and demonstration, not production deployment. The project uses SQLite by default. Chart.js is loaded from its public CDN, so the interactive chart requires an internet connection; the numerical result list remains available as part of the page.

## Additional information for course staff

Create at least a few categories through the admin interface before recording the demonstration. Register two or more ordinary accounts to demonstrate that one account can create a poll while another account votes and comments. Demonstrate the single-choice, multiple-choice, and ranked-choice flows, then show the results chart, dashboard, bookmarks, notifications, and poll closing. The admin interface can be used to review reports.

The application requires authentication to vote, comment, bookmark, and report content. A user can vote only once per poll. Poll creators can close their own polls. Polls marked unlisted are not shown in public discovery. This is a course demonstration project and has not been configured for production hosting, email delivery, or high-volume traffic.

Before deployment, set a private `DJANGO_SECRET_KEY` environment variable, set `DJANGO_DEBUG=False`, configure secure hosts and HTTPS settings, and use a production-grade database and web server. The fallback key in the development settings is for local coursework only and must not be used for a public deployment.
