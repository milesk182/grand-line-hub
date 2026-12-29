# Grand Line Hub
#### Video Demo: https://drive.google.com/file/d/1gv9-z8bDSVp9wdk-lQDu3G3d77kbU-Ub/view?usp=sharing
#### Description:

**Grand Line Hub** is a full-stack Flask and SQLite web application designed for *One Piece* fans to track their watch progress, explore a searchable directory of characters and bounties, save personal favorites, and enlist in the Straw Hat Grand Fleet. Built as my CS50x final project, the app combines server-side routing, user authentication, relational database modeling, and asynchronous JavaScript (`fetch()`) updates into a clean, responsive dashboard.

## Features

- **Home Dashboard (`/`):** Features a custom hero banner with the Thousand Sunny layered under a dark-ocean to crimson gradient, paired with live SQLite statistics showing the logged-in user's canon arc completion percentage, total indexed characters, and current Grand Fleet recruit count.
- **User Authentication (`/register`, `/login`, `/logout`):** Secure account registration and login powered by Werkzeug password hashing (`generate_password_hash` and `check_password_hash`) and server-side filesystem sessions via `Flask-Session`.
- **Watch Guide & Progress Tracker (`/tracker`):** Lists canon and filler arcs from *Romance Dawn* through *Elbaph*. Users can filter out filler arcs (`?hide_filler=1`) and toggle arcs as completed. Using JavaScript `fetch()` requests to `/tracker/toggle/<arc_id>`, rows, buttons, and the progress bar update instantaneously without reloading the page or resetting scroll position.
- **Searchable Character Directory (`/characters`):** Displays 30+ indexed characters with a custom Jinja `beli` filter that formats bounties cleanly (e.g., `฿ 3,000,000,000`). Users can search by name, alias, or affiliation and toggle bookmarks instantly via `/bookmarks/toggle/<character_id>`.
- **Personal Favorites (`/favorites`):** Displays the logged-in user's saved characters queried through a `JOIN` between `characters` and `bookmarks`, allowing one-click removal.
- **Straw Hat Crew Roster (`/crew`):** Showcases the Straw Hat Pirates with square 64×64px portraits, roles, and current bounties, alongside an honorary section for Nefertari Vivi.
- **Story Arcs Overview (`/arcs`):** Provides a quick reference guide to the major sagas of the series.
- **Join the Grand Fleet (`/join`):** Full Create, Read, and Delete (CRUD) workflow backed by the `recruits` table. Users can submit their pirate name, desired role, Devil Fruit, and dream, view the full roster, and remove entries via `/join/delete/<recruit_id>`.

## Project Structure

- **`app.py`:** Main Flask application handling all routes, authentication checks, custom Jinja `beli` filter, SQLite queries via CS50's `SQL` library, and JSON API responses for `fetch()` toggles.
- **`helpers.py`:** Utility module containing the `apology()` error-rendering helper and the `@login_required` decorator used to protect private routes.
- **`grandline.db`:** SQLite database containing six relational tables:
  - `users` (`id`, `username`, `hash`)
  - `characters` (character metadata, Devil Fruit, affiliation, arc introduced, and bounty)
  - `bookmarks` (`id`, `user_id`, `character_id` with a `UNIQUE(user_id, character_id)` constraint and index on `user_id`)
  - `arcs` (saga name, arc name, episode range, episode count, and `is_filler` flag)
  - `user_progress` (tracks completed arcs per user)
  - `recruits` (stores Grand Fleet applications with `name`, `role`, `devil_fruit`, `dream`, and `created_at`)
- **`static/styles.css`:** Custom styling layered on top of Bootstrap 5, including the `.hero` banner background and gradient overlay, non-wrapping gold `.bounty-badge` pills, and `.crew-avatar` square portrait framing (`object-fit: cover`).
- **`static/script.js`:** Client-side JavaScript attaching submit listeners to Watch Tracker forms and `.bookmark-form` buttons so toggles run asynchronously via `fetch()` with the `X-Requested-With: fetch` header, updating the DOM in place without page reloads.
- **`static/images/`:** Local image assets including `sunny.jpg` for the home hero banner and individual `.png` portraits for the Straw Hat crew (`luffy.png`, `zoro.png`, `jinbe.png`, `sanji.png`, `robin.png`, `usopp.png`, `franki.png`, `brook.png`, `nami.png`, `choper.png`, and `vivi.png`).
- **`templates/`:** Jinja2 templates extending `layout.html` (`index.html`, `characters.html`, `favorites.html`, `crew.html`, `arcs.html`, `tracker.html`, `join.html`, `login.html`, `register.html`, and `apology.html`).
- **`requirements.txt`:** Lists Python dependencies required to run the Flask application.

## Design Choices

One key design decision was using asynchronous `fetch()` calls for both the Watch Tracker and Character Bookmark toggles. Early versions used standard HTML form POST redirects, which forced a full page reload and jumped users back to the top of the list after every click. Returning compact JSON payloads when the `X-Requested-With: fetch` header is present kept the backend routes simple while still falling back gracefully to normal form submissions if JavaScript is unavailable.

Another deliberate choice was hosting crew portraits and the Thousand Sunny banner locally in `static/images/` rather than linking to external URLs, ensuring fast loading and preventing broken images over time.

## How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
