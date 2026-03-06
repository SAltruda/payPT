import { createBrowserRouter } from "react-router";
import { Layout } from "./layout";
import { Dashboard } from "./pages/Dashboard";
import { History } from "./pages/History";

export const router = createBrowserRouter([
  {
    path: "/",
    Component: Layout,
    children: [
      { index: true, Component: Dashboard },
      { path: "history", Component: History },
    ],
  },
]);