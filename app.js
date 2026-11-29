// Owner: Jacob and Mason
// Hash router + nav bar

import { renderGuest } from "./pages/guest.js";
import { renderLogin } from "./pages/login.js";
import { renderActive } from "./pages/active.js";
import { renderArchive } from "./pages/archive.js";
import { renderAddItem } from "./pages/add-item.js";

const routes = {
  "#/": renderGuest,
  "#/login": renderLogin,
  "#/admin/active": renderActive,
  "#/admin/archive": renderArchive,
  "#/admin/add": renderAddItem,
};

function router() {
  const hash = location.hash || "#/";
  const render = routes[hash] || renderGuest;

  const nav = document.getElementById("nav");

  nav.innerHTML = `
    <a href="#/">Home</a> |
    <a href="#/login">Login</a> |
    <a href="#/admin/active">Active Items</a> |
    <a href="#/admin/archive">Archive</a> |
    <a href="#/admin/add">Add Item</a>
  `;

  const app = document.getElementById("app");

  render(app);
}

window.addEventListener("hashchange", router);
window.addEventListener("load", router);
