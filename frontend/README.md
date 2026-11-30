# ParkEase frontend

The frontend is a Vue 3 single-page app built with Vite.

## Run locally

```sh
npm install
npm run dev
```

The Flask API runs on `http://localhost:8000` by default. To use another API
origin, create a `.env.local` file in this directory and set:

```sh
VITE_API_BASE_URL=http://localhost:8000
```

The API's allowed browser origin can be configured with `FRONTEND_ORIGIN`
(defaults to `http://localhost:5173`). The app includes user, merchant, and
admin workspaces; authenticated routes require a valid session from login.

Run `npm run build` to create the production bundle in `dist/`.
