// Rebuilds the three page shells: node gen.mjs
import { writeFileSync } from "node:fs";
const desc = "David Pareja is a computer science student at Pace University in New York who builds browser extensions, web apps and AI tools.";
for (const [id, t] of [["index", "David Pareja"], ["showcase", "Showcase, David Pareja"], ["read", "Speed read, David Pareja"]]) writeFileSync(id + ".html", `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>${t}</title>
<meta name="description" content="${desc}">
<link rel="icon" href="assets/mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/style.css?v=18">
<script>try{document.documentElement.dataset.theme=localStorage.getItem("nyc-theme")||"light"}catch(e){document.documentElement.dataset.theme="light"}</script>
</head>
<body data-page="${id}">
<a class="skip" href="#main">Skip to content</a>
${id === "showcase" ? "" : '<div class="blur" aria-hidden="true"></div>\n'}<main id="main" tabindex="-1"><noscript><h1>David Pareja</h1><p>${desc}</p></noscript></main>
<script src="content.js?v=18"></script>
${id === "showcase" ? '<script src="assets/vendor/three.min.js"></script>\n<script src="assets/geo.js?v=18"></script>\n<script src="assets/music.js?v=18"></script>\n<script src="assets/city.js?v=18"></script>\n' : ""}<script src="assets/app.js?v=18"></script>
</body>
</html>
`);
