import { defineRailway, postgres, project, service } from "railway/iac";

export default defineRailway(() => {
  const db = postgres("db");

  const app = service("app", {
    start: "streamlit run app.py --server.address 0.0.0.0 --server.port $PORT",
    env: {
      DATABASE_URL: db.env.DATABASE_URL,
    },
  });

  const api = service("api", {
    root: "api",
    start: "uvicorn main:app --host 0.0.0.0 --port $PORT",
    healthcheck: "/health",
    env: {
      DATABASE_URL: db.env.DATABASE_URL,
    },
  });

  return project("life-os", { resources: [app, api, db] });
});
