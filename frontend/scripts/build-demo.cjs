const { spawnSync } = require("node:child_process");
const { readFileSync, writeFileSync } = require("node:fs");
const path = require("node:path");

const root = path.join(path.dirname(module.filename), "..");
const cli = path.join(root, "node_modules", "expo", "bin", "cli");
const result = spawnSync(process.execPath, [cli, "export", "--platform", "web"], {
  cwd: root,
  env: {
    ...process.env,
    EXPO_PUBLIC_DEMO_MODE: "true",
    EXPO_PUBLIC_BACKEND_URL: "",
    EXPO_NO_DOTENV: "1",
  },
  stdio: "inherit",
});
if (result.error) throw result.error;
if (result.status !== 0) process.exit(result.status ?? 1);

const output = path.join(root, "dist");
const indexPath = path.join(output, "index.html");
const index = readFileSync(indexPath, "utf8");
if (!index.includes("</head>")) throw new Error("Balise head absente de l'export Expo");

const restore = `<script>
try {
  var path = sessionStorage.getItem("ebc-pages-path");
  sessionStorage.removeItem("ebc-pages-path");
  if (path && (path === "/EBC-Playbook" || path.startsWith("/EBC-Playbook/") || path.startsWith("/EBC-Playbook?") || path.startsWith("/EBC-Playbook#"))) {
    history.replaceState(null, "", path);
  }
} catch (error) {
  console.error("Impossible de restaurer le lien de la démo", error);
}
</script>`;
writeFileSync(indexPath, index.replace("</head>", `${restore}</head>`));
writeFileSync(
  path.join(output, "404.html"),
  `<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>EBC Playbook</title></head>
<body><p>Redirection vers la démo… <a href="/EBC-Playbook/">Ouvrir l'accueil</a></p>
<script>
try {
  sessionStorage.setItem("ebc-pages-path", location.pathname + location.search + location.hash);
} catch (error) {
  console.error("Impossible de conserver le lien de la démo", error);
}
location.replace("/EBC-Playbook/");
</script></body></html>`,
);
